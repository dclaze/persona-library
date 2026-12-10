# Where persona evidence comes from

This is a starter **source corpus**: a reviewable catalog of evidence, datasets,
and their limits. It does not contain downloaded third-party datasets or real
people's personal records. The repository's current persona cards and behavior
examples are invented. The goal is to progressively replace assumptions with
documented evidence while preserving a clear distinction between the two.

## The short version

1. Pick one question, such as “What does a person check before buying an item?”
2. Start with a fictional hypothesis, such as “compares total prices.” Label it
   **invented and unvalidated**, and write down alternatives, including people who
   do not compare prices. Avoid presenting an assumed demographic stereotype as a
   fact about everyone in a group.
3. Find relevant studies, task datasets, surveys, and people who agree to take
   part. Record where each source came from and what its terms allow.
4. Separate evidence into training, validation, and a locked test set by person
   where known. Make a card from training evidence; compare its predictions with
   independent observations the card did not see.
5. Publish the card, its limitations, and aggregate evaluation only when sharing
   is allowed. Keep identifying records and participant-level traces private.

## Starter source catalog

These entries point to original publishers. They are **candidates**, not blanket
permission to scrape, train, redistribute, or claim any group is represented.
Check the exact version and its terms for the intended use before importing data.

| Source | What it can contribute | What it cannot establish | Access and reuse to check |
|---|---|---|---|
| [UCI Online Shoppers Purchasing Intention](https://archive.ics.uci.edu/dataset/468/online) | 12,330 shopping-session feature rows and purchase outcomes; a documented new/returning visitor flag. | It does not provide individual longitudinal histories, personality labels, or page-by-page trajectories. Session summaries may contain information unavailable at the intended prediction time. | UCI lists CC BY 4.0. Attribute the source and verify the timing and provenance of each feature before use. |
| [MovieLens 1M](https://grouplens.org/datasets/movielens/1m/) | One million dated movie ratings from 6,040 users, with pseudonymous user IDs and voluntarily supplied age range, gender and occupation fields. | It measures historical movie ratings, not website-click behavior or validated personality traits. The data describes selected users from 2000. | The [dataset README](https://files.grouplens.org/datasets/movielens/ml-1m-README.txt) permits research subject to terms, prohibits redistribution without permission, and requires permission for commercial or revenue-bearing use. Do not republish the data. |
| [Open-Source Psychometrics raw data](https://openpsychometrics.org/_rawdata/) | Voluntary, self-reported Big Five questionnaire items and selected demographics; the 2014 listed dataset has 19,719 responses. | Questionnaire answers are not observed website actions; the online respondents are self-selected, and labels do not prove fixed behavioral categories. | The project describes research consent; verify each dataset's license and the intended use and redistribution terms before importing. |
| [AnnoDIFP interviews](https://catalog.ldc.upenn.edu/LDC2025S06) and [telephone conversations](https://catalog.ldc.upenn.edu/LDC2025S10) | English human speech and transcripts paired with self-reported personality scores, including conversational and laboratory tasks. | Personality assessments are self-reports; task conversations are not evidence of independent web clicks or browsing behavior. Transcripts are automatically generated. | Licensed LDC releases; access and fees require checking. Verify terms before training or publishing anything derived. |
| [Switchboard Dialog Act Corpus](https://convokit.cornell.edu/documentation/switchboard.html) | Transcripts of 1,155 real telephone conversations with speaker IDs and dialogue-act labels. | Topic-prompted calls are not website behavior; no Big Five labels are listed. Processed transcripts remove disfluencies that matter for style. | ConvoKit lists CC BY-NC-SA 3.0; check the dataset and derivative terms, including noncommercial restriction. |
| [CANDOR conversation corpus](https://huggingface.co/datasets/betterup/candor-tabular) | Naturalistic recorded conversations and accompanying data for interaction research. | Access is gated; it does not by itself validate website usage or persona fidelity. | License requires approval, restricts redistribution and synthetic media of participants, and imposes additional conditions; verify intended outputs are allowed. |
| [PANDORA paper](https://aclanthology.org/2021.socialnlp-1.12/) | Research on public Reddit comments partially labeled with personality and demographic information. | Online comments and self-disclosed or inferred labels are not necessarily representative or a validated personality assessment. They are not linked to observed browsing actions. | Public posts do not establish permission for model training, redistribution or impersonation. Review source terms and participant privacy before any use; the paper alone is not a data license. |
| [Mind2Web](https://github.com/OSU-NLP-Group/Mind2Web) | Human-collected web task instructions and action sequences; task, website and domain generalization. | A tested shard did not expose participant IDs, so it cannot by itself support a person-held-out persona test; task success is not personality fidelity. | Project states CC BY 4.0 for its dataset; check exact data, attribution, underlying site content, intended use and participant provenance. |
| [WebArena](https://github.com/web-arena-x/webarena) | Realistic self-hosted websites and tasks for testing whether an agent can complete workflows. | Task completion alone does not show that a simulated person behaves like a human. | Check code, environment, website contents, individual dataset licenses and hosting requirements separately. |
| [Android in the Wild](https://github.com/google-research/google-research/tree/master/android_in_the_wild) | Human-collected mobile interface screens, instructions and actions. | Collected demonstrations alone do not establish an individual's enduring preferences or consent to personality modeling. | Inspect dataset terms separately from repository code; examine image privacy, participant grouping and intended uses before download or reuse. |
| [WebLINX](https://github.com/McGill-NLP/weblinx) | Website navigation with multi-turn dialogue, for studying how context and conversation affect actions. | Navigation and dialogue data do not automatically provide a representative sample or independent individual profiles. | Its repository notes dataset terms differ from code terms; check dataset card, site content, participant grouping and consent. |
| [American Time Use Survey](https://www.bls.gov/tus/data.htm) | Official survey microdata and documentation for broad patterns in how people spend time. | A diary activity or population average does not predict a particular person's next click. Survey population, geography, year, weights and uncertainty matter. | Review the specific files, documentation, disclosure restrictions and reuse conditions. |
| [Pew Research Center datasets](https://www.pewresearch.org/datasets/) | Survey data and documented questions for examining attitudes and distributions relevant to a chosen topic. | Survey answers are self-reports, and a result from one sample or date need not describe another population or behavior. | Downloads require an account; check [dataset terms](https://www.pewresearch.org/about/terms-and-conditions/) and any study-specific terms. Some terms limit redistribution; do not mirror the dataset. |
| [Generative Agent Simulations of 1,000 People](https://arxiv.org/abs/2411.10109) | A published example of conditioning agents on interviews and comparing outputs with participants' responses and repeat responses. | Its results are specific to the study, participants, measures and models; they do not validate arbitrary web behavior. | Read the paper and its access procedures; do not assume interviews or individual agents are publicly redistributable. |
| [Persona-driven bias study](https://openreview.net/pdf?id=kGteeZ18Ir) | Evidence that persona prompting can introduce stereotypical assumptions, useful for designing bias checks. | It is a bias study, not an observed-behavior dataset for building realistic shoppers. | Cite the paper; check the associated code and outputs' individual terms before reuse. |

For more dataset-specific readiness findings, see [dataset readiness](07-dataset-readiness.md).
The larger [research map](01-research-map.md) contains additional studies and libraries.

## Collecting new evidence

The most relevant evidence will often come from a small study designed around the
exact task. Recruit people with informed permission, explain the intended modeling,
evaluation and sharing, and record the scope and withdrawal process. Give each
participant the same clear task in a controlled test storefront; record the
available options, their choice, context and, if they agree, their explanation.
Recruit across relevant contexts and report who was and was not represented.

Keep identity and contact information separate from coded observations with
restricted access and a retention plan. A person's permission to participate is
not automatically permission to publish their traces, train a model on them, or
redistribute an adapter. Do not invent participant IDs for existing datasets that
lack them. Collect only what's needed, and follow the detailed
[collection and provenance guide](03-collection-and-provenance.md).

For public internet sources, confirm access rights, site terms, individual privacy,
licensing and intended use before collecting. Public access and `robots.txt` alone
are not permission to republish or train. Public posts also reflect who chooses to
post, so they are a biased sample of both the population and real behavior.

## Record each source before use

Keep a source ledger for each version. A minimal **illustrative** record is:

```json
{
  "source_id": "fictional-shopper-v1",
  "kind": "synthetic",
  "title": "Invented storefront choices",
  "origin": "Created as a teaching fixture",
  "version_or_retrieved": "v1",
  "access_and_reuse_basis": "Project-created fictional example",
  "consent_scope": "No real participants",
  "allowed_use": "Demonstration and engineering tests",
  "population_and_context": "None; a fictional storefront scenario",
  "known_limitations": "Not evidence of human behavior",
  "transformations": "Manually authored persona and event rows",
  "data_location": "examples/synthetic_events.jsonl"
}
```

For a real source, additionally record the source URL, owner, version and retrieval
date, source and dataset licenses, access and reuse permissions, relevant consent,
retention and removal contact, checksum, transformations, sample and sampling
method, permitted outputs and the path to any restricted records. Some details
belong in a private ledger rather than a public repository.

## From source to a useful persona

| Input | Operation | Output |
|---|---|---|
| An invented assumption or permitted source | Extract a narrow claim and alternatives; identify its source and uncertainty. | A testable hypothesis, not an assertion about a demographic group. |
| Training observations | Summarize goals, constraints and tendencies without including held-out answers. | A versioned persona card with source IDs and explicit limits. |
| Persona card, situation and available actions | Ask a baseline or model for its predicted next action. | A predicted action or distribution; model scores need calibration before being interpreted as probabilities. |
| Predictions and held-out observations from independent people | Compare against simple baselines, examine error and uncertainty, and report sample and coverage. | A bounded evaluation, which may disconfirm the hypothesis. |

For the current fictional starting point, see
[`examples/personas.json`](../examples/personas.json) and
[`examples/synthetic_events.jsonl`](../examples/synthetic_events.jsonl).
They exercise the mechanics only. The [evaluation protocol](02-evaluation-protocol.md)
describes the next step needed to make claims about actual people.
