# Evaluation protocol

A persona is a hypothesis about behavior under particular conditions. Evidence of
fidelity must come from held-out real observations, not from the persona's own
prompt or from other generated personas.

## 1. Specify the claim first

Record the target population, recruitment criteria, geography/language, sampling
method, app version, task, device, timeline, success criteria and intended use.
Example: "Among consenting first-time shoppers in this study, predict the first of
three page actions when choosing a low-cost item." This is not a prediction of
all shoppers or of the same people in unrelated situations.

Freeze the choices, measurement definitions, model version, temperature/scoring,
prompt, sources, baseline, split, exclusion rules and thresholds before looking at
test outcomes. Document incomplete tasks, withdrawals, nonresponse and failures.

## 2. Gather independent observations

Recruit people with informed consent and fair compensation. Record actual actions,
choices and task outcomes in a controlled staging site. Separate the material used
to construct a profile from the later observation to predict. Recruit multiple
people per target segment and several tasks; people are not interchangeable.
Record browser conditions, task wording, accessibility needs voluntarily, and
website version. Do not infer personal characteristics from protected traits.

Each event needs: `event_id`, pseudonymous `participant_id`, `persona_id`,
`scenario_id`, `split`, `observation`, `choices`, `observed_action`, and
`evidence_kind` (`human` or `synthetic`). Keep re-identification keys, consent
forms, raw screenshots, and sensitive information outside the repository. The
fixture format is illustrated in `examples/synthetic_events.jsonl`. The software
cannot verify whether a dataset labeled `human` is authentic or consented; the
researcher must audit its provenance independently.

## 3. Hold out the right things

- **Unseen people:** no participant crosses train/validation/test. The shipped
  validator enforces this. It tests generalization to new sampled people, not a
  real individual the model was built from.
- **Unseen scenarios:** keep task/site IDs separate as well; use
  `--holdout scenarios` to reject overlap. This is stricter and measures a
  different claim.
- **Personal twin:** if explicitly consented, split that individual's sessions
  chronologically instead. The included evaluator deliberately rejects participant
  overlap and does **not** implement this protocol.
- Group by source/conversation and deduplicate near copies; exact ID checks alone
  do not catch paraphrases, shared templates, leaked labels or pretrained memorization.

Use validation to select prompts, adapters, features and thresholds; lock a final
model before a test. Repeated inspection of the test set consumes its independence.
Record data hashes and versions and retain a sealed later replication set.

## 4. Compare alternatives on identical evidence

At minimum use uniform guessing and train-only frequency baselines. Compare a
persona-free local model, the same model with a persona, retrieval, and optionally
an adapter. Vary one change at a time. Use identical observed page state and choices;
never include the target action or later information in the prompt. Record model
revision, prompts, seed, dependencies and failures. This repository currently
implements the simple baselines and a persona-conditioned local MLX model; a
persona-free model comparison remains future work. An optional external MLX LM
training command can build a LoRA adapter from the exported training split.

## 5. Measure what matters

- **Action accuracy:** fraction of held-out observations where the highest-scored
  action matches the observed next action; tie-breaking favors the first option.
- **Multiclass Brier score and log loss:** compare predicted probabilities to human
  choices; lower is better. The local LM's length-normalized likelihood softmax is
  uncalibrated, so test calibration instead of assuming it is a probability.
- **Calibration:** compare confidence and observed frequency in bins; ECE varies
  with binning and small samples, and should be accompanied by reliability plots.
- **Uncertainty:** paired bootstrap interval for log-loss improvement over uniform,
  resampling whole participants. It is descriptive for the sampled participants;
  tiny samples and nonrandom recruitment can make intervals misleading.
- **Slices:** show per-persona, scenario, accessibility, device and other consented
  relevant strata with counts and uncertainty. Avoid publishing tiny identifiable
  groups. Check spread, rare actions and stereotype amplification, not only means.
  The report includes total variation distance between empirical and mean predicted
  action distributions for each persona/scenario/choice set; small slices are noisy.
- **Trajectory fidelity:** compare action sequence, page dwell time, hesitation,
  errors, exits and task success to human sessions; counterfactual task versions
  reveal whether behavior changes appropriately. The code records synthetic traces;
  it does not yet calculate human trajectory or dwell-time fidelity.
- **Human review:** blinded expert and participant review of plausible versus
  faithful behavior, with a rubric, inter-rater agreement, error examples and an
  adjudication plan. An LLM judge is a supplementary instrument whose agreement
  with humans must itself be measured.

## 6. Publish a bounded claim

Publish dataset provenance and permissible aggregate metrics, sample sizes,
uncertainty, consent/recruitment, missing data, baseline comparison, subgroup gaps,
failed trials and model limitations. Synthetic demo results are system smoke tests,
not evidence of human validity. Do not claim a persona is representative or a model
is ready for sensitive decisions until the corresponding human validation supports
that exact claim. Nothing here establishes fitness for employment, housing, credit,
health, political targeting or decisions about individuals.
