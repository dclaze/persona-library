# Status

State: DELIVERED INITIAL PUBLIC RELEASE — fictional demos and a research corpus;
real-person fidelity has not been established.

Public repository: https://github.com/dclaze/persona-library
Interactive site: https://dclaze.github.io/persona-library/

## Current evidence

- The public Persona Library release is a clean snapshot with a separate history.
  Its published archive was checked for personal and provider-specific terms; its
  model adapter has no embedded safetensors metadata. The site rendered and its
  fictional prediction control and repository link were exercised in a browser.
- The release snapshot passed 24 local tests and GitHub Actions run 48610006982;
  Pages deployment run 48610058096 succeeded for commit `2de0b1d`.
- The superseded repository is private; anonymous checks returned 404 for it
  and for the previously cached historical source file.
- The README now introduces the persona library, its source files, contribution
  path and input/output pipeline. `research/08-end-to-end-pipeline.md` explains
  the steps, fictional examples, evaluation and a proposed hosting architecture.
  The hosting design has not been deployed by this project.
- `research/09-persona-source-corpus.md` catalogs candidate datasets, studies,
  provenance requirements and limitations; it includes links and metadata, not
  downloaded third-party data or real participant records.
- Four invented persona cards, an offline storefront simulation, a conservative
  one-page collector, a provenance inspector, participant-separated benchmarking,
  a prompt-masked training export, local MLX scoring and external prediction import.
- The optional local base model and a 10-step LoRA adapter were actually run against
  16 fictional held-out events. Results and precise limitations are documented in
  `experiments/synthetic-demo.md`; the synthetic-only adapter is included with a
  sanitized configuration. Base weights and real-person data are not included.
- The research map links foundational model papers, empirical persona studies,
  counterevidence, real navigation datasets, source policies and 15 open-source tools.
- The public demo includes a baseline decision explorer and synthetic benchmark
  comparison. A desktop browser and a 400-pixel viewport were checked locally;
  the published site rendered, its prediction control worked and its research
  link opened the public repository.
- 24 local automated tests passed; JavaScript syntax checks passed. GitHub
  Actions run 48598424482 passed for commit `175b820`; Pages deployment run
  48598422454 passed. The initial CI runner did not support Python 3.9; pinning
  Ubuntu 24.04 resolved it. Source, data and commit author were privacy-audited;
  the repository contains fictional examples rather than personal transcripts.
- The released adapter was trained from the checked synthetic-only input; its
  configuration contains no local paths and its tensor header has no metadata.
  Loading the sanitized artifact reproduced the original held-out fixture results.
- A private loopback-only model host now serves an interactive fictional persona
  studio, including local chat and next-action scoring. It is separate from the
  static public site and from this conversation. The private endpoint was rendered
  and both model paths were exercised, including after service restart; a 400-pixel
  viewport was inspected. Physical-phone rendering is not confirmed. Deployment
  details remain in the host's private local status file, outside this repository.

## Remaining work

There is no verified human participant dataset, no persona-fidelity claim, no
large-scale crawler, retrieval system or live browser agent. A searchable persona
registry and per-persona adapter switching are ideas, not implemented features.
A consented human study is future work and would need a preregistered protocol,
independent participants, locked test data, simple baselines and replication.
A sample of the Mind2Web training data lacked participant IDs, so it cannot
establish person-separated fidelity without additional provenance.
