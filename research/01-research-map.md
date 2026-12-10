# Research map: modeling a person versus testing a model

Reviewed 2026-12-10. This is a curated research starting point, not an exhaustive
systematic review. A preprint is evidence to investigate, not a settled fact.
Numbers refer to the cited study's models, participants and tasks, not to this project.

## The central question

Can a constructed persona predict choices made by members of a clearly defined
population, on specified tasks, beyond a simple baseline? That is testable. The
stronger claim that a model can reproduce any person or predict behavior in every
application is not established. Believable prose, an accurate survey response, and
a successful shopping task each measure different things.

### Foundational models

1. [Attention Is All You Need](https://arxiv.org/abs/1706.03762) introduced the Transformer architecture. Read it for self-attention, positional information and encoder/decoder structure; it does not establish persona fidelity.
2. [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165) investigates scaling and in-context learning. It motivates prompt baselines before training.
3. [LoRA](https://arxiv.org/abs/2106.09685) freezes base weights and trains low-rank updates. It makes adaptation cheaper, but does not by itself show the adapted behavior is valid.
4. [QLoRA](https://arxiv.org/abs/2305.14314) studies adapter training with a quantized base. Check hardware, model, dataset and licensing rather than extrapolating its resource results to every setup.
5. [Retrieval-Augmented Generation](https://arxiv.org/abs/2005.11401) combines generation with retrieved material. Retrieval changes the evidence in context; fine-tuning changes parameters. Evaluate retrieval and response separately.

### Simulating people

6. [Generative Agents](https://arxiv.org/abs/2304.03442) combines memory, reflection, planning and observations in a 25-agent environment. Its believable sandbox behavior is not proof of individual or population prediction.
7. [Generative Agent Simulations of 1,000 People](https://arxiv.org/abs/2411.10109) uses interviews with 1,052 participants and compares simulated and human survey/experimental responses. The reported result is encouraging for the measured tests; it does not validate all behavior on all websites.
8. [SCOPE: Socially-Grounded Persona Framework](https://arxiv.org/abs/2601.07110) compares demographic-only with richer psychographic representations. Demographics alone explained little of response similarity in that study; task-relevant values and context are better starting hypotheses.
9. [Answering the persona, not the person](https://arxiv.org/abs/2611.27449) reports that profile cues can overdetermine model answers and suppress individual variation. Check individual, subgroup and distributional results rather than only aggregate averages. Preprint.
10. [The Personality Trap](https://arxiv.org/abs/2602.03334) finds demographic skews and stereotyping in generated synthetic populations. Measure representation and association errors; avoid mapping a demographic label directly to behavior.
11. [Lost in Simulation](https://arxiv.org/abs/2601.17087) finds differences between LLM simulators and real users in agentic evaluation. Simulated users should not automatically replace human participants. Preprint.
12. [Mind the Sim2Real Gap](https://arxiv.org/abs/2603.11245) compares user simulators with a human protocol. It is directly relevant to evaluating the simulator, not just the assistant interacting with it. Preprint.
13. [RealUserSim](https://arxiv.org/abs/2605.20204) studies grounding simulator behavior in real conversations and highlights amplified directives. Its data and access terms must be assessed separately; do not assume published examples may be redistributed. Preprint.

### Website and app behavior

14. [WebArena](https://arxiv.org/abs/2307.13854) tests task completion in reproducible website environments. Task completion is not the same as human-like decision making; record both.
15. [WebVoyager](https://arxiv.org/abs/2401.13919) studies multimodal real-site actions and automatic evaluation. Browser task capability is a separate axis from personality fidelity.
16. [Mind2Web](https://github.com/OSU-NLP-Group/Mind2Web) provides human demonstrations and website tasks. Useful for navigation benchmarking; it does not by itself provide consented persona labels.
17. [Android in the Wild](https://github.com/google-research/google-research/tree/master/android_in_the_wild) provides human-collected Android UI demonstrations. Device actions are not automatically representative personality data.
18. [AndroidControl](https://github.com/google-research/google-research/tree/master/android_control) supplies mobile app demonstrations and emphasizes generalization to unfamiliar apps and tasks. Check dataset terms and privacy before use.
19. [WebLINX](https://github.com/McGill-NLP/weblinx) investigates web navigation and dialogue. Inspect task, site, participant and license splits before comparing results.

### Data collection and rights

20. [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.html) defines the Robots Exclusion Protocol and states that robots rules are not access authorization. A robots allowance does not grant copyright or privacy rights.
21. [UK ICO: lawful basis for web scraping](https://ico.org.uk/about-the-ico/what-we-do/our-work-on-artificial-intelligence/response-to-the-consultation-series-on-generative-ai/the-lawful-basis-for-web-scraping-to-train-generative-ai-models/) discusses purpose, necessity, balancing and transparency for personal data. Applicability varies by jurisdiction and facts.
22. [EDPB: allocation of responsibilities in AI data scraping](https://www.edpb.europa.eu/system/files/2026-10/edpb_guidelines-at-a-glance_ai-scraping_en.pdf) explains possible controller/processor responsibilities. Reuse of a scraped dataset still needs its own review.

## What this means for a first experiment

Choose one population defined by task-relevant behavior, one website task and one
consented human dataset. Pre-register the test, isolate participants and optionally
sites, compare the local model to simple baselines, report uncertainty and errors,
and seek replication on a new set of people. Do not publish personal data or claim a
fictional synthetic fixture validates real people. See [the evaluation protocol](02-evaluation-protocol.md).
