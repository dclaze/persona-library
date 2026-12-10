"""Score choice distributions on participant-separated observations."""
from collections import Counter, defaultdict
import hashlib
import json
import math
import random
from pathlib import Path

SPLITS = {'train', 'validation', 'test'}

def load_jsonl(path):
    rows = []
    for i, line in enumerate(Path(path).read_text(encoding='utf-8').splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise ValueError(f'Invalid JSON on line {i}: {e.msg}') from e
    return rows

def validate(rows, holdout='people'):
    if not rows:
        raise ValueError('Dataset is empty.')
    people, events, scenarios, evidence = {}, set(), defaultdict(set), set()
    for n, row in enumerate(rows, 1):
        required = ['event_id', 'participant_id', 'persona_id', 'scenario_id', 'split', 'observation', 'choices', 'observed_action', 'evidence_kind']
        missing = [k for k in required if k not in row]
        if missing:
            raise ValueError(f'Row {n}: missing {missing}.')
        if any(not isinstance(row[k], str) or not row[k].strip() for k in required if k != 'choices'):
            raise ValueError(f'Row {n}: text fields must be nonempty strings.')
        if row['split'] not in SPLITS:
            raise ValueError(f'Row {n}: invalid split.')
        if row['event_id'] in events:
            raise ValueError(f'Row {n}: duplicate event_id.')
        events.add(row['event_id'])
        old = people.setdefault(row['participant_id'], row['split'])
        if old != row['split']:
            raise ValueError(f'Participant {row["participant_id"]} appears in multiple splits.')
        scenarios[row['scenario_id']].add(row['split'])
        choices = row['choices']
        if not isinstance(choices, list) or len(choices) < 2 or any(not isinstance(c, str) or not c.strip() for c in choices) or len(set(choices)) != len(choices):
            raise ValueError(f'Row {n}: choices must be distinct nonempty strings.')
        if row['observed_action'] not in choices:
            raise ValueError(f'Row {n}: observed_action is not among choices.')
        if row['evidence_kind'] not in ('synthetic', 'human'):
            raise ValueError(f'Row {n}: evidence_kind must be synthetic or human.')
        evidence.add(row['evidence_kind'])
    if len(evidence) != 1:
        raise ValueError('Do not mix human and synthetic evidence in the same benchmark.')
    if not any(r['split'] == 'train' for r in rows) or not any(r['split'] == 'test' for r in rows):
        raise ValueError('At least one training and one test row are required.')
    if holdout == 'scenarios' and any(len(s) > 1 for s in scenarios.values()):
        raise ValueError('Scenario appears in multiple splits under scenario holdout.')
    if holdout not in ('people', 'scenarios'):
        raise ValueError('holdout must be people or scenarios.')
    return {'participants': len(people), 'events': len(rows), 'evidence_kind': next(iter(evidence)), 'holdout': holdout}

class Uniform:
    name = 'uniform'
    def probabilities(self, row):
        return {c: 1 / len(row['choices']) for c in row['choices']}

class Frequency:
    """Train-only scenario frequencies, Laplace smoothing; no participant identifiers."""
    name = 'train_frequency'
    def __init__(self, rows):
        self.counts = defaultdict(Counter)
        for row in rows:
            if row['split'] == 'train':
                self.counts[row['scenario_id']][row['observed_action']] += 1
    def probabilities(self, row):
        counts = self.counts[row['scenario_id']]
        scores = {c: counts[c] + 1 for c in row['choices']}
        total = sum(scores.values())
        return {c: n / total for c, n in scores.items()}

class SegmentFrequency:
    """A simple persona-and-scenario conditional baseline fitted only on training data."""
    name = 'persona_frequency'
    def __init__(self, rows):
        self.counts = defaultdict(Counter)
        for row in rows:
            if row['split'] == 'train':
                self.counts[(row['persona_id'], row['scenario_id'])][row['observed_action']] += 1
    def probabilities(self, row):
        counts = self.counts[(row['persona_id'],row['scenario_id'])]
        scores = {c: counts[c] + 1 for c in row['choices']}
        total = sum(scores.values())
        return {c:n/total for c,n in scores.items()}

class RecordedPredictions:
    """Compare predictions from any model, joined exactly to held-out event IDs."""
    name = 'recorded_predictions'
    def __init__(self, path, rows):
        records = load_jsonl(path)
        self.records = {}
        for record in records:
            event_id = record.get('event_id')
            if not event_id or event_id in self.records or not isinstance(record.get('probabilities'), dict):
                raise ValueError('Prediction rows require a unique event_id and a probabilities object.')
            self.records[event_id] = record['probabilities']
        expected = {r['event_id'] for r in rows if r['split'] == 'test'}
        if set(self.records) != expected:
            raise ValueError('Prediction IDs must match all and only the held-out test events.')
    def probabilities(self,row): return self.records[row['event_id']]

def check_probs(choices, probs):
    if set(probs) != set(choices):
        raise ValueError('Predictions must contain exactly the presented choices.')
    if any(not isinstance(p, (float, int)) or not math.isfinite(p) or p < 0 or p > 1 for p in probs.values()):
        raise ValueError('Probabilities must be finite numbers between 0 and 1.')
    if not math.isclose(sum(probs.values()), 1.0, abs_tol=1e-6):
        raise ValueError('Probabilities must sum to one.')

def evaluate(rows, policy, seed=42, bootstraps=1000, holdout='people'):
    meta = validate(rows, holdout)
    test = [r for r in rows if r['split'] == 'test']
    uniform = Uniform()
    details = []
    for row in test:
        probs = policy.probabilities(row)
        check_probs(row['choices'], probs)
        actual = row['observed_action']
        chosen = max(row['choices'], key=lambda c: probs[c])
        u = uniform.probabilities(row)
        details.append({'event_id':row['event_id'], 'participant_id':row['participant_id'], 'persona_id':row['persona_id'],
            'scenario_id':row['scenario_id'], 'observed_action':actual, 'predicted_action':chosen, 'probabilities':probs,
            'correct':int(chosen == actual), 'confidence':probs[chosen],
            'brier':sum((probs[c] - int(c == actual))**2 for c in row['choices']),
            'log_loss':-math.log(max(probs[actual], 1e-15)),
            'uniform_log_loss':-math.log(u[actual])})
    def mean(values):
        values = list(values)
        return sum(values)/len(values)
    by_person = defaultdict(list)
    for d in details: by_person[d['participant_id']].append(d)
    # Resample entire participants, not individual correlated events.
    rng = random.Random(seed)
    ids = sorted(by_person)
    deltas = []
    if len(ids) >= 2 and bootstraps > 0:
        for _ in range(bootstraps):
            draw = [d for _ in ids for d in by_person[rng.choice(ids)]]
            deltas.append(mean(d['uniform_log_loss'] - d['log_loss'] for d in draw))
        deltas.sort()
    bins = []
    for j in range(10):
        chunk = [d for d in details if min(int(d['confidence']*10), 9) == j]
        if chunk:
            bins.append({'range':f'{j/10:.1f}-{(j+1)/10:.1f}', 'count':len(chunk), 'confidence':mean(d['confidence'] for d in chunk), 'accuracy':mean(d['correct'] for d in chunk)})
    ece = sum(b['count']/len(details)*abs(b['confidence']-b['accuracy']) for b in bins)
    personas = {}
    for pid in sorted(set(d['persona_id'] for d in details)):
        group = [d for d in details if d['persona_id'] == pid]
        personas[pid] = {'events':len(group), 'participants':len({d['participant_id'] for d in group}), 'accuracy':mean(d['correct'] for d in group), 'log_loss':mean(d['log_loss'] for d in group)}
    grouped = defaultdict(list)
    for d in details:
        grouped[(d['persona_id'],d['scenario_id'],tuple(sorted(d['probabilities'])))].append(d)
    distributions = []
    for (persona, scenario, choices), group in sorted(grouped.items()):
        observed = {c:sum(d['observed_action']==c for d in group)/len(group) for c in choices}
        predicted = {c:mean(d['probabilities'][c] for d in group) for c in choices}
        tv = .5 * sum(abs(predicted[c]-observed[c]) for c in choices)
        distributions.append({'persona_id':persona,'scenario_id':scenario,'events':len(group),
            'participants':len({d['participant_id'] for d in group}), 'observed':observed,
            'predicted':predicted,'total_variation':tv})
    return {**meta, 'policy':policy.name, 'test_events':len(details), 'test_participants':len(ids),
        'accuracy':mean(d['correct'] for d in details), 'brier':mean(d['brier'] for d in details),
        'log_loss':mean(d['log_loss'] for d in details), 'uniform_log_loss':mean(d['uniform_log_loss'] for d in details),
        'log_loss_improvement_over_uniform':mean(d['uniform_log_loss']-d['log_loss'] for d in details),
        'participant_bootstrap_95_interval':([deltas[int(.025*(len(deltas)-1))], deltas[int(.975*(len(deltas)-1))]] if deltas else None),
        'calibration_ece':ece, 'calibration_bins':bins, 'by_persona':personas,
        'distribution_slices':distributions,
        'mean_context_total_variation':sum(d['events']*d['total_variation'] for d in distributions)/len(details), 'results':details,
        'interpretation':('SYNTHETIC EXAMPLE: illustrates scoring only; no human validity is established.' if meta['evidence_kind']=='synthetic' else 'Labeled as human by the dataset owner; provenance and consent are not independently verified. Evidence applies only to the sampled people, tasks and collection conditions.')}

def dataset_sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
