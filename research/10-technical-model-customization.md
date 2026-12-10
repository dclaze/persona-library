# What does it mean to build a custom persona model?

## Three different things called a model

1. **A persona configuration:** text and settings passed to a general-purpose
   model. The model's learned weights do not change.
2. **An adapted model:** an existing base model plus new learned weights. These
   weights are trained on examples of the desired task or behavior.
3. **A model trained from scratch:** a new architecture and/or set of weights
   trained on a large corpus. This is much more expensive and is not needed to
   start this project.

The repository currently has option 2 as a teaching experiment: a LoRA adapter
trained on invented action-choice examples, for a separately downloaded
`mlx-community/Qwen3-1.7B-4bit` base model. The adapter is real trained model
weights, but neither its training data nor benchmark contains real people.
See the [experiment receipt](../experiments/synthetic-demo.md).

## What happens in a transformer

For a typical decoder-only language model, the tokenizer converts input text into
integer token IDs. An embedding table maps each token to a vector; positional
information is incorporated. At each transformer layer, learned matrix projections
produce queries (Q), keys (K) and values (V). Causal self-attention computes
`softmax(QKᵀ / sqrt(d_k) + mask) V`, letting each position incorporate information
from earlier positions, not future tokens. Feed-forward layers, residual
connections and normalization further transform the vectors. Details vary by
architecture. The final layer produces vocabulary logits, which a decoding method
uses to select the next token. The selected token is appended and the process
repeats. [Transformer paper](https://arxiv.org/abs/1706.03762).

The model weights are the learned numerical parameters of those projections and
other layers. Inference runs the learned computation on an input. Normal inference
does not update those parameters, even though different context produces different
outputs. The model may be local, self-hosted or an externally managed model; it
does not have to be a frontier model.

## Prompting versus RAG versus fine-tuning

**Prompt conditioning.** Construct a text input such as:

```text
Persona: A shopper who compares total price before buying.
Situation: Product page has price, reviews, and returns information.
Question: What does the shopper check first?
```

The model computes a distribution over possible continuations conditioned on those
tokens. This is contextual conditioning, sometimes called putting instructions in
the context window. No persona-specific learned weights are created.

**Retrieval-augmented generation (RAG).** Offline, break a permitted corpus into
passages and index them, perhaps by computing vector embeddings. At request time,
search for relevant passages using the scenario, select a few, and add them to
the prompt. The generator still consumes context as input; retrieval determines
which context to supply. Retrieval may use keyword search, vectors, or a hybrid.
RAG does not inherently train the generator's weights, although some systems train
the retriever. This project does not currently implement RAG. See the
[original RAG paper](https://arxiv.org/abs/2005.11401).

**LoRA fine-tuning.** Collect input/target pairs, such as a persona and scenario
paired with an observed action. Run a training loop: compute the loss between
predicted token distributions and target tokens, backpropagate gradients, and
update a small set of additional parameters. In a common LoRA layer the effective
weight is `W_effective = W + sBA`, where `W` is the frozen base matrix, `A` and
`B` are small learned low-rank matrices, and `s` is a scaling factor. The adapter
can be stored separately and applied to a compatible base. Unlike a prompt, this
is a persistent parameter change. It does not guarantee accurate human behavior,
and it may overfit the data. [LoRA paper](https://arxiv.org/abs/2106.09685).

Fine-tuning, prompting and RAG can be combined. A fine-tuned model can still
receive a persona and retrieved evidence in its context. Each addition needs its
own comparison and evaluation.

## What we can realistically build now

- Create and version an open library of persona cards, fabricated examples and
  documented research sources.
- Run a local base model and the included trained adapter to score a bounded set
  of next actions. The current adapter was trained for action choices, not proven
  to sustain realistic conversations or represent human personalities.
- Host a compatible base model using a managed service, pass a persona in each request,
  and build an authenticated API around it. This is a proposed deployment, not a
  current service.
- For independently observed, consented participants, create train/validation/test
  splits by person, compare held-out predictions with actual actions, and evaluate
  simple and model-based baselines. This human dataset does not yet exist here.
- Train additional adapters on suitable data and assess them against the base
  model and simpler approaches. First establish source rights and participant
  consent. If deploying the existing MLX adapter elsewhere, validate model-format
  compatibility or conversion and re-evaluate the deployed result.

We cannot currently claim a model represents a real person, a demographic group,
or a reliable website-using agent. A particular prediction may be correct without
establishing broader fidelity. Website behavior over multiple steps also needs an
execution environment, an action policy and trajectory-level evaluation.

## Concrete inference flow

```text
persona card + scenario + allowable actions
   → prompt serializer → tokenizer → base weights + optional LoRA weights
   → action scores or generated response → application
```

For scoring, the local implementation computes length-normalized continuation
log likelihood for each supplied action and applies softmax to the resulting
scores. The returned numbers are relative to that choice set, sensitive to
wording, and not automatically calibrated real-world probabilities. The
[protocol](02-evaluation-protocol.md) explains held-out comparisons, baselines,
calibration, uncertainty and leakage.
