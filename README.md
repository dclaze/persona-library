# Persona Library

An open, evaluation-first project for learning how language models and simulated
users work. Define a fictional persona, run it in a controlled scenario, and
compare predictions with observations from **independent, consenting people**.

[Explore the interactive research site](https://dclaze.github.io/persona-library/) ·
[Research map](research/01-research-map.md) · [Evaluation protocol](research/02-evaluation-protocol.md) ·
[Open-source landscape](research/05-open-source.md) · [Participant study plan](research/06-participant-study.md)

## Start here: an open persona library

This project is a shared library of persona definitions, example behavior and
ways to test predictions. A persona is a **hypothesis** about behavior in a
specific situation, not a description that applies to everyone in a group.

| Step | Input | Output |
|---|---|---|
| 1. Choose | A question about a task, such as how someone shops | A specific behavior to predict |
| 2. Source | Fictional examples, or permitted and consented evidence | Documented examples and their provenance |
| 3. Prepare | Examples of situations and actions | Clean data, split by person into training, validation and test sets |
| 4. Build | Training examples and a pretrained model | A persona card and, optionally, a small trained model adapter |
| 5. Evaluate | Predictions and held-out observations | Scores, comparisons with simple baselines, and limitations |
| 6. Serve | An evaluated persona and a model | An application or API that can answer requests |

The full [step-by-step pipeline](research/08-end-to-end-pipeline.md) follows one
example from source to prediction. Start with the [persona source](examples/personas.json),
[fictional behavior examples](examples/synthetic_events.jsonl), and
[contribution guide](CONTRIBUTING.md). See the [technical model guide](research/10-technical-model-customization.md)
for prompting, RAG, transformers and LoRA. The [source corpus](research/09-persona-source-corpus.md)
catalogs potential studies and datasets. All current persona examples are fictional.

```text
source evidence → persona card + examples → base model (+ optional adapter)
                                         → predictions → independent evaluation
                                         → app / API → user
```

The model and API are separate: a website can invoke a hosted model, but the
public site in this repository is currently a static demonstration. The
[pipeline guide](research/08-end-to-end-pipeline.md#hosting-and-the-web-sdk)
explains a provider-neutral hosting design.

> **Current evidence:** all example people and behavior in this repository are
> invented. The included scores exercise the evaluation pipeline; they say nothing
> about how accurately a persona predicts real people. A model of any personality
> in any setting is a research goal, not a demonstrated capability.

## The idea

```text
permitted sources + study design → profile hypothesis → model / baseline
   → observe a sandbox → predict actions → compare to held-out human behavior
   → error analysis, uncertainty, independent replication → share bounded results
```

A persona has goals, context and uncertainty. A simulator needs a model, an
observation, allowable actions and an environment. A benchmark needs genuine
independent outcomes: convincing synthetic narratives are not a substitute.

## Try it without an API key

Python 3.9 or newer; no third-party dependencies for the default commands.
Run from the repository root:

```sh
python3 -m persona_lab simulate --persona review-reader
python3 -m persona_lab simulate --persona support-seeker
python3 -m persona_lab benchmark --policy uniform
python3 -m persona_lab benchmark --policy frequency
python3 -m persona_lab benchmark --policy segment
python3 -m unittest discover -s tests -v
```

The simulation is a fictional in-memory storefront: it cannot open real websites,
make purchases or contact people. The benchmark scores 16 invented test events
from eight fabricated held-out participants. Results include action accuracy,
multiclass Brier score, log loss, calibration bins, total variation by scenario,
participant-cluster bootstrap intervals, subgroup counts and individual predictions.
It enforces participant separation, exact IDs, valid probability distributions,
and optionally separate scenarios. No real-human fidelity has been established.

A [small adapter trained solely on the fictional examples](models/synthetic-adapter/)
is included for sharing. It is a teaching artifact and requires the separately
downloaded public base model.

## Run a local language model

On Apple silicon, create a Python 3.12 environment and install
[MLX LM](https://github.com/ml-explore/mlx-lm); weights are a separate download
and have separate terms. The example experiment used `mlx-lm==0.32.2`,
`mlx==0.32.5` and a locally stored `mlx-community/Qwen3-1.7B-4bit` model at
revision `3b1b1768f8f8cf8351c712464f906e86c2b8269e`. No model API key is required.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install mlx-lm==0.32.2
python -m persona_lab benchmark --policy mlx --model /path/to/local-model \
  --output outputs/base-report.json
python -m persona_lab benchmark --policy mlx --model /path/to/local-model \
  --adapter models/synthetic-adapter --output outputs/included-adapter-report.json
```

The model scores each available action label using length-normalized continuation
log likelihood and a softmax. Those scores are **not calibrated probabilities**;
option wording, order, context and tokenization can affect results. Results files
include model paths and participant IDs; keep them private when appropriate.

## Host the interactive model privately

The public research site is static. To run the actual local model interactively,
the private studio uses this path:

```text
browser → private network connection → local web server → local model → response
```

With MLX LM installed and a local copy of the base model, start the loopback-only
host with:

```sh
PERSONA_MODEL_PATH=/path/to/local-model python -m persona_lab.web --port 18772
```

Open `http://127.0.0.1:18772/` on that same machine. The studio offers a fictional
persona conversation and next-action scoring with the base model or included
adapter. It does not send messages to an existing coding-assistant conversation or
retain chat history. The adapter was trained for action choices, so its chat output
is experimental. No API key is required.

For another device, forward the loopback port through a private encrypted network.
The host has no login of its own: **every device allowed through that private route
can use the model**. Do not expose the server directly to a public network. Set
`PERSONA_ALLOWED_HOST` to the exact private address used in the URL. On macOS,
`scripts/install_private_host.py --help` explains the optional per-user background
service. Tailscale or another tunnel is configured separately; private HTTP
connections use the tunnel's encryption and may be labeled "Not Secure" by browsers.

### Train an adapter on the fictional example

This is a short instructional run, not a validated personality model. Export never
writes the test split. A new output directory is required to avoid overwrites.

```sh
python -m persona_lab export-training --output private_data/sft
python -m mlx_lm lora --model /path/to/local-model --train --data private_data/sft \
  --mask-prompt --num-layers 4 --batch-size 1 --iters 10 --val-batches 2 \
  --learning-rate 0.0001 --steps-per-report 1 --steps-per-eval 5 --save-every 10 \
  --adapter-path private_data/adapter --seed 42
python -m persona_lab benchmark --policy mlx --model /path/to/local-model \
  --adapter private_data/adapter --output outputs/adapter-report.json
```

Do not include evaluation labels in prompts or use the test set to tune the model.
The training command saves the final adapter; choose a checkpoint using validation,
not the test set, for a real study. See [the experiment receipt](experiments/synthetic-demo.md)
for the deliberately limited example and its results.

## Bring any model's predictions

For each test `event_id`, write a JSONL row with `probabilities`, a mapping from
**every** presented choice to a nonnegative number summing to one. Every and only
held-out test event must appear, with no duplicates. Then run:

```sh
python3 -m persona_lab benchmark --policy predictions \
  --predictions examples/synthetic_predictions.jsonl
python3 -m persona_lab benchmark --data private_data/events.jsonl \
  --policy predictions --predictions private_data/predictions.jsonl \
  --output outputs/report.json
```

This scores recorded predictions; it does not call an external model for you.
Choose the person or scenario holdout before collecting test labels. The validator
checks IDs and split membership, but cannot detect all semantic duplicates, source
leakage, violations of consent, or pretrained memorization.

## Collect evidence responsibly

A deliberately limited collector fetches one explicitly allowed public HTTPS page;
it checks robots rules, blocks redirects and private IP destinations, caps size,
and writes a new private file. It does **not** infer consent, legal basis or license.
The source owner’s terms, rights and individual privacy still require review.

```sh
python3 -m persona_lab collect https://example.org/example-page \
  --allow-domain example.org --access-basis 'Documented access permission' \
  --reuse-basis 'Documented permission for this specific use' \
  --output private_data/example.jsonl
python3 -m persona_lab inspect-sources private_data/example.jsonl
```

The URL above is a placeholder, not an invitation to collect it. The collector
fails closed on missing robots files, unsupported wildcard rules, inaccessible
sources and redirects. It honors supported crawl-delay rules for its two requests;
operators must rate-limit repeated invocations. It does not bypass logins, CAPTCHAs,
or rate controls, and is not a broad crawler. Review [collection and provenance](research/03-collection-and-provenance.md)
before collecting real content. Do not commit human traces, consent records,
identifiers, collected pages, private model weights, API keys or private evaluation reports.

## Research and status

- [Research map](research/01-research-map.md): foundational work, evidence for and against persona simulation, and behavior datasets.
- [Evaluation protocol](research/02-evaluation-protocol.md): pre-registration, holdouts, baselines, calibration, uncertainty and group reporting.
- [Collection and provenance](research/03-collection-and-provenance.md): rights, consent, selection bias, records and removal.
- [Building models](research/04-building-models.md): model layers, adaptation, retrieval and agent environments.
- [Open-source landscape](research/05-open-source.md): reusable model, agent and evaluation libraries.
- [Participant study](research/06-participant-study.md): plan for the first real-world validation.
- [Dataset readiness](research/07-dataset-readiness.md): what existing web and mobile traces can and cannot establish.
- [Pipeline walkthrough](research/08-end-to-end-pipeline.md): inputs and outputs from source to a working persona.
- [Source corpus](research/09-persona-source-corpus.md): candidate research and datasets, provenance and reuse checks.
- [Current status](STATUS.md): implemented work, known limits and next milestones.

This repository contains no real participants, raw personal corpus, or base-model
weights. It is not a
validated replacement for user research or a basis for consequential decisions.
