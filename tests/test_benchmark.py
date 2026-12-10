import copy
import json
import math
import tempfile
import unittest
from pathlib import Path
from persona_lab.benchmark import Frequency, RecordedPredictions, SegmentFrequency, Uniform, evaluate, load_jsonl, validate, check_probs
from persona_lab.sandbox import run
from persona_lab.sources import import_sources
from persona_lab.training import export_training

DATA = Path(__file__).parents[1] / 'examples/synthetic_events.jsonl'

class BenchmarkTests(unittest.TestCase):
    def setUp(self): self.rows=load_jsonl(DATA)
    def test_fixture_is_explicitly_synthetic(self):
        result=evaluate(self.rows,SegmentFrequency(self.rows),bootstraps=40)
        self.assertEqual(result['evidence_kind'],'synthetic')
        self.assertIn('no human validity',result['interpretation'])
        self.assertEqual(result['test_participants'],8)
        self.assertEqual(result['test_events'],16)
    def test_participant_leakage_rejected(self):
        rows=copy.deepcopy(self.rows)
        target=next(x for x in rows if x['split']=='test')
        target['participant_id']=next(x['participant_id'] for x in rows if x['split']=='train')
        with self.assertRaisesRegex(ValueError,'multiple splits'): validate(rows)
    def test_unseen_scenarios_mode_rejects_reuse(self):
        with self.assertRaisesRegex(ValueError,'Scenario appears'): validate(self.rows,holdout='scenarios')
    def test_train_baseline_never_uses_test_labels(self):
        before=SegmentFrequency(self.rows)
        rows=copy.deepcopy(self.rows)
        for r in rows:
            if r['split']=='test': r['observed_action']=r['choices'][0]
        after=SegmentFrequency(rows)
        test=next(x for x in rows if x['split']=='test')
        self.assertEqual(before.probabilities(test),after.probabilities(test))
    def test_metrics_and_bootstrap_are_reproducible(self):
        a=evaluate(self.rows,Uniform(),seed=2,bootstraps=100)
        b=evaluate(self.rows,Uniform(),seed=2,bootstraps=100)
        self.assertEqual(a,b)
        self.assertAlmostEqual(a['log_loss'],math.log(3))
        self.assertAlmostEqual(a['brier'],2/3)
        self.assertEqual(a['participant_bootstrap_95_interval'],[0.,0.])
    def test_invalid_distribution_rejected(self):
        for p in ({'a':1.0},{'a':-0.1,'b':1.1},{'a':float('nan'),'b':1.0}):
            with self.assertRaises(ValueError):check_probs(['a','b'],p)
    def test_perfect_predictions_match_observed_distributions(self):
        class OracleForTestOnly:
            name='test_oracle'
            def probabilities(self,row): return {c:float(c==row['observed_action']) for c in row['choices']}
        result=evaluate(self.rows,OracleForTestOnly(),bootstraps=0)
        self.assertEqual(result['accuracy'],1)
        self.assertEqual(result['mean_context_total_variation'],0)
    def test_cannot_mix_synthetic_and_human_evidence(self):
        rows=copy.deepcopy(self.rows);rows[0]['evidence_kind']='human'
        with self.assertRaisesRegex(ValueError,'mix human and synthetic'):validate(rows)
    def test_duplicate_event_rejected(self):
        with self.assertRaisesRegex(ValueError,'duplicate'):validate(self.rows+[self.rows[0]])
    def test_sandbox_differs_by_fictional_persona_without_network(self):
        policy=SegmentFrequency(self.rows)
        a=run('review-reader',policy); b=run('support-seeker',policy)
        self.assertEqual(a['trace'][0]['action'],'read reviews')
        self.assertEqual(b['trace'][0]['action'],'check returns')
        self.assertIn('no network',a['environment'])
    def test_source_import_outputs_no_raw_text(self):
        result=import_sources(Path(__file__).parents[1]/'examples/source_metadata.jsonl')
        self.assertEqual(len(result['sources']),1)
        self.assertNotIn('text',result['sources'][0])
    def test_training_export_never_exports_test_examples(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'training'
            manifest=export_training(DATA,Path(__file__).parents[1]/'examples/personas.json',out)
            self.assertEqual(manifest['train_examples'],24)
            self.assertEqual(manifest['validation_examples'],8)
            self.assertEqual(manifest['test_examples_exported'],0)
            self.assertFalse((out/'test.jsonl').exists())
            self.assertEqual(len(load_jsonl(out/'train.jsonl')),24)
            with self.assertRaises(FileExistsError):export_training(DATA,Path(__file__).parents[1]/'examples/personas.json',out)
    def test_external_predictions_must_match_exact_test_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'predictions.jsonl'
            records=[{'event_id':r['event_id'],'probabilities':Uniform().probabilities(r)} for r in self.rows if r['split']=='test']
            p.write_text(''.join(json.dumps(r)+'\n' for r in records))
            self.assertAlmostEqual(evaluate(self.rows,RecordedPredictions(p,self.rows),bootstraps=0)['log_loss'],math.log(3))
            p.write_text(''.join(json.dumps(r)+'\n' for r in records[:-1]))
            with self.assertRaisesRegex(ValueError,'all and only'):RecordedPredictions(p,self.rows)

if __name__=='__main__': unittest.main()
