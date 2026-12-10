# Building the system, one layer at a time

## The pipeline

```mermaid
flowchart LR
  A[Permitted sources] --> B[Curate, deduplicate, document]
  B --> C[Split by person and task]
  C --> D[Persona card and examples]
  D --> E[Base model + prompt]
  D --> F[Optional retrieval]
  C --> G[Optional LoRA training]
  E --> H[Action probabilities]
  F --> H
  G --> H
  H --> I[Sandbox observations and actions]
  I --> J[Compare with held-out humans]
  J --> K[Publish scoped results]
```

The arrows describe a possible system, not a claim every component is implemented.
This repository implements cards, explicit event schemas, baselines, an optional
local model scorer, supervised-data export, an in-memory sandbox, reports, and a
conservative single-page collector. External MLX LM can train an adapter from the
exported examples. It does not implement large-scale crawling, retrieval, a live
browser agent, participant recruitment or human-data collection.

## What an LLM is doing

A tokenizer maps text to token IDs. Embeddings and attention-based transformer
layers transform those IDs into a distribution over the next token. Pretraining
optimizes prediction over a large corpus; instruction tuning changes behavior using
examples. At inference time, prompt text changes the context, not the weights.
A retrieved document is context too; a trained adapter updates a small set of
additional weights. Quantization reduces storage/compute precision; it does not
itself teach a personality.

To make a website-using agent, a model needs an environment: observe the page,
choose a bounded action, apply it in a sandbox, inspect the resulting state, and
repeat until a goal or stop condition. Task success, action similarity, willingness
to abandon, and safety are distinct metrics. A browser automation framework can
execute actions, but this project intentionally does not drive external sites.

## Choose the least complex comparison first

1. Uniform and training-set frequencies, which require no model.
2. Frozen pretrained model with the same task and no persona.
3. The same model conditioned on a persona; evaluate the improvement and regressions.
4. Add source-retrieved evidence and compare on held-out people and sites.
5. Only then consider a LoRA adapter; track weights, data version, splits, training
   seed and inference parameters. Compare against the same frozen base.

Our optional MLX scorer scores each available next-action label using a local
language model; normalized token likelihoods are converted to a softmax over the
provided options. These are relative, uncalibrated scores and depend on wording,
tokenization and the supplied option set. This repository exports training data;
external MLX LM performs training, and a small adapter trained on fictional examples
is included. Its synthetic benchmark score is not an estimate of human fidelity.
