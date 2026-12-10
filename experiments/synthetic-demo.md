# Reproducibility receipt: invented-persona smoke test

This is a fixture-level engineering check, **not a real-user study**. All profiles,
participants, page observations and action labels were fabricated to test the
pipeline. The segment baseline has an intentional advantage because the synthetic
actions were created from the same simple profile rules it can learn. These numbers
are not model quality claims about real people.

## Setup

- Dataset: `examples/synthetic_events.jsonl`, SHA-256
  `eada57ca47f022d4132039fce4cf8daa4b61cce3fe2e2dc86f0c78bc750a6e45`.
- Four fictional profiles; 24 train events, 8 validation events and 16 test events.
  Participants never appear in more than one split. Test: 8 fictional participants,
  two events each. Scenario types are reused across splits.
- Base: `mlx-community/Qwen3-1.7B-4bit`, revision
  `3b1b1768f8f8cf8351c712464f906e86c2b8269e`; Python 3.12.15,
  `mlx-lm` 0.32.2, `mlx` 0.32.5, `transformers` 5.27.0; Apple silicon.
- Adapter: LoRA rank 8, last 4 layers, batch size 1, prompt-masked loss,
  learning rate 0.0001, 10 iterations, seed 42. This run uses the final checkpoint;
  its validation loss fell from 7.599 at step 1 to 0.022 at step 10. Validation
  batches are small and synthetic; the decline is not evidence of generalization.
- Options were scored using length-normalized continuation likelihoods and a softmax;
  no separate probability calibration was applied. Exact ties resolve to first option.

| Method | Top-1 match | Log loss ↓ | Multiclass Brier ↓ |
|---|---:|---:|---:|
| Uniform | 43.8% | 1.099 | 0.667 |
| Persona-conditioned train frequency | 93.8% | 0.492 | 0.229 |
| Base language model | 56.2% | 3.933 | 0.939 |
| Base + 10-step adapter | 68.8% | 1.106 | 0.502 |

The adapter improved this fixture's top-1 and Brier scores relative to the base;
its log loss was slightly worse than uniform. The persona-frequency baseline was
strongest on this deliberately simple fixture. This mixed result illustrates why
one score alone is insufficient. The participant-bootstrap 95% interval for adapter
log-loss improvement over uniform was approximately [-1.29, 0.74], based on eight
invented participants and 1,000 seeded resamples; it is not a real-world interval.
The sanitized synthetic-only adapter is included in `models/synthetic-adapter`;
it can also be retrained with the commands in the README. The adapter configuration
excludes machine-specific training paths and the base weights are not included.

Run the CLI to obtain full reports, calibration bins, persona slices, action
probabilities, dataset hash and the participant-cluster bootstrap. Exact model scores
can vary with library versions, hardware and model revision. A real assessment needs
independent consented people, preregistered outcomes, documented provenance, and
separate generalization tests; the fixture validates none of those claims.
