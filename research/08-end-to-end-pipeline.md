# From source material to a working persona

This guide follows the path from an idea to a persona a website could use. The
included examples are fictional. No result in this repository demonstrates that
a model accurately predicts real people.

## New to language models?

- An **LLM** is software trained on many examples of text to predict what text
  comes next. Its learned numbers are called **weights**.
- A **transformer** is the neural-network design used by many LLMs. It uses
  attention to relate pieces of the input to one another when predicting text.
- A **token** is a piece of text, sometimes a word or part of a word. The model
  takes tokens in, calculates scores for possible next tokens, and selects one;
  repeating this produces a response.
- **Training** changes weights using examples. **Inference** runs existing
  weights to produce an output. A prompt supplies input during inference; a
  prompt alone does not train or change those weights.
- A **persona card** is ordinary structured text describing a hypothetical user.
  It is not itself a separate LLM. An **adapter** is a small set of additional
  trained weights that works alongside a compatible base model.

For example: our program reads a persona card, adds “A shopper sees prices,
reviews and returns. What do they check first?”, and sends that text to a model.
The model generates “compare prices.” The program records the answer and compares
it with an unseen observation. That model run is inference; comparing the answer
is evaluation. Neither proves the invented persona represents real people.

## The short version

| Step | Input | What happens | Output |
|---|---|---|---|
| 1. Define | A question about a task | Pick a behavior, context and measure | A testable prediction |
| 2. Source | Invented examples, or properly permitted sources and consenting participants | Record provenance, rights, limitations and consent | Source records and candidate examples |
| 3. Prepare | Source records | Clean and split by participant before fitting anything | Training, validation and held-out test examples |
| 4. Describe | Training evidence | Write a bounded persona card; label assumptions | A versioned, sourced persona definition |
| 5. Predict | Persona, scenario and a pretrained model | Prompt the model; optionally retrieve evidence or train an adapter | A predicted response or next action |
| 6. Verify | Predictions, held-out observations and simple baselines | Score accuracy, confidence and failure cases | An evaluation report, with uncertainty and limitations |
| 7. Use | An evaluated persona, model and application | Serve the model and let an authorized client invoke it | A response or proposed action to inspect |

The first version can start with an invented stereotype or hypothesis: for
example, a shopper who checks prices. Label it fictional and unvalidated. Avoid
assuming a demographic group shares a particular behavior. Real evidence and
held-out tests are how a hypothesis earns support for a specific task.

## 1. Define the question

**Input:** A task and a behavior we want to understand.
**Output:** A question that can be measured.

Example: Given the same online store page, does the persona first compare prices,
read reviews or check returns? This predicts one action in one situation, not a
whole person's personality. Define the choices and what counts as success before
looking at the final test answers.

## 2. Gather evidence and record where it came from

**Input:** Fictional examples or sources that are permitted for the intended use.
**Output:** A catalog of sources and candidate examples.

Fictional examples are a convenient starting point for checking that the system
works. For real research, possible sources include consented interviews or
observed task sessions, public research papers, and datasets whose terms allow
the intended use. Document source links, access and reuse rights, dates,
collection methods and limitations. A publicly accessible page is not automatically
licensed for reuse, and robots rules do not grant consent. Keep identifiable
participant material and consent records out of the public repository.

The [starter source corpus](09-persona-source-corpus.md) catalogs candidate research
and datasets. The [source collection guide](03-collection-and-provenance.md)
describes the checks. The collector fetches one explicitly allowed page; it is
not a general-purpose scraper and does not determine rights or consent.

## 3. Turn material into examples and keep a test set aside

**Input:** Documented material, such as a scenario and an observed action.
**Output:** Structured examples divided into training, validation and test sets.

For example, this invented record says a fictional person in a store scenario
chose to compare prices:

```json
{"event_id":"example-1","participant_id":"fictional-1","persona_id":"careful-comparer","scenario_id":"browse","split":"train","observation":"A fictional store shows an item. Choose what to examine first.","choices":["compare prices","read reviews","check returns"],"observed_action":"compare prices","evidence_kind":"synthetic"}
```

Training examples inform the persona or adapter. Validation examples guide
choices during development. **Test examples stay hidden until the final check.**
Keep every event for the same participant in only one split; otherwise the model
can appear to predict new people simply by seeing them during training. Consider
holding out scenarios and websites as separate, harder tests.

See the actual [example events](../examples/synthetic_events.jsonl) and the
[evaluation protocol](02-evaluation-protocol.md). The example above illustrates
format; it is not an observed real person.

## 4. Make the persona card

**Input:** Training examples and documented assumptions.
**Output:** A small, versioned definition that can be shared and inspected.

The included [careful comparer](../examples/personas.json) has an ID, description,
goal and limits. For a research-backed card, also document which sources support
its claims, what situations it covers, what is uncertain and how it was evaluated.
Don't expose private participant records in a public card. A collection of these
cards is the beginning of the open-source persona library.

## 5. Make a prediction with an existing model

**Input:** A persona card, a scenario, available actions and a pretrained model.
**Output:** The model's answer or action scores.

Start by putting the persona card and scenario in the model's prompt. For the
shopper example, the model may choose “compare prices.” This uses a base model
someone already trained; it does **not** create a new LLM or change its weights.
Compare the same model without the persona to learn whether the card helps.

There are more involved options when they are useful:

- **Retrieval:** find relevant permitted source excerpts and include them in the
  prompt. This is proposed; this repository does not implement retrieval.
- **Fine-tuning:** use training examples to adjust model weights. A LoRA adapter
  is a small set of extra weights used with the original base model. This repository
  exports fictional training examples, and external MLX LM trained the included
  [synthetic adapter](../models/synthetic-adapter/). The base weights are separate.
- **Pretraining from scratch:** train an entire language model over a very large
  corpus. This is a different and substantially more resource-intensive project;
  it is not required to make the first persona.

| Approach | What changes | Advantages | Tradeoffs |
|---|---|---|---|
| Persona in prompt | Text sent on each request | Fast to build, easy to inspect and change personas | Uses context each time; model may ignore instructions or apply them inconsistently |
| Retrieval plus prompt | Relevant stored evidence is selected and added to the request | Can reference updatable evidence without retraining | Needs an index and source permissions; poor retrieval can mislead or leak information |
| Fine-tuned adapter | A small set of extra learned weights is trained | May improve a narrow task with good examples; adapter can be versioned | Needs training data, compatible serving, separate evaluation and maintenance; can overfit |
| Full model training | Many or all model weights are trained | Maximum control over training, architecture and data | Much greater data, compute, engineering and evaluation burden |

Start with a persona card and a managed base model, then measure it against a
simple baseline. Add retrieval or an adapter only if it improves a held-out test
for the intended task. No approach guarantees a faithful simulation of a person.

The local scorer assigns relative scores to the available action labels. Those
scores are not calibrated probabilities and can change when choices are reworded.
See [building models](04-building-models.md) and the [training commands](../README.md#train-an-adapter-on-the-fictional-example).

## 6. Verify predictions against observations

**Input:** Predictions, held-out observed actions, and baseline predictions.
**Output:** A report showing where the system succeeds, fails and is uncertain.

Compare predictions with independent, consenting people's held-out actions in the
same task. Compare against simple alternatives, such as choosing uniformly or
using training-set action frequencies. Report action accuracy, calibration,
multiclass Brier score and log loss; examine per-person and task slices and
uncertainty. A convincing conversation alone does not verify behavior. Separate
next-action prediction from long sequences, completed tasks and behavior on new
websites, which need their own tests.

The [existing experiment](../experiments/synthetic-demo.md) uses 16 invented test
events from eight invented participants. Its strongest simple baseline had 93.8%
accuracy, versus 68.8% for the adapter. This tiny fixture was constructed from
simple rules favorable to the baseline. It tests plumbing, not human fidelity;
it does not establish which method works for real people. More real observations
and independent replication are needed.

## 7. Put it in an app

**Input:** An evaluated model, a chosen persona, an application request and
appropriate permissions.
**Output:** A reply, action scores or a proposed action.

```text
training: permitted source → examples → persona and optional adapter → evaluation
request:  app + user request → persona + model → answer / action → app
```

The current [public site](https://dclaze.github.io/persona-library/) is a
static demonstration. The optional local studio runs a model separately; it is
not connected to this conversation. Its fictional storefront is an in-memory
simulation, not a live browser agent.

### Hosting and the web SDK

One **proposed**, not yet deployed, provider-neutral setup:

```text
website → JavaScript SDK → authenticated API → orchestration → model service → result
```

The browser signs in and sends a short-lived user token to the API. The backend
validates the token, checks which personas the user may access, and invokes a
model service using server-side credentials. The SDK wraps sign-in and API calls;
it does not contain a long-lived service secret. Add usage limits and appropriate
logging. A persona card is request context, not a new set of model weights.

To host an adapter, select a runtime compatible with both the base weights and the
adapter format, package or convert them as needed, deploy the runtime, and rerun
the evaluation against the deployed endpoint. The included adapter uses an
Apple-specific runtime; compatibility with another host must be established and
its behavior re-evaluated. This custom route is future work, not a deployed service.

For a website-using agent, the model also needs an execution environment: observe
an allowed page, choose a permitted action, execute it, and observe the new state.
That loop needs explicit action permissions and a separate evaluation; it is not
implemented by this repository.

## Try and contribute

Run `python3 -m persona_lab simulate --persona careful-comparer` to see the
fictional environment, and `python3 -m persona_lab benchmark --policy frequency`
to score a simple baseline. See the [README](../README.md) for requirements and
more commands. To add another fictional card and examples, follow
[CONTRIBUTING.md](../CONTRIBUTING.md). A real-person study must establish consent,
rights, privacy protections, provenance and an independent test before results are
shared.
