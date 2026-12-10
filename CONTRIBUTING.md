# Contributing

## Add a fictional persona

1. Pick a narrow task and write a fictional persona with an ID, description, goal,
   and explicit limits. See [`examples/personas.json`](examples/personas.json).
2. Add invented situations, available actions and outcomes to
   [`examples/synthetic_events.jsonl`](examples/synthetic_events.jsonl). Use unique
   event and fictional participant IDs; keep each participant in one split only.
3. Run the tests and benchmark below. Explain how the examples were invented and
   what the persona does not establish. Submit a pull request with those details.

The [pipeline guide](research/08-end-to-end-pipeline.md) explains each file's role
and how to evaluate a contribution. Fictional personas are fixtures, not proof of
how a real demographic or individual behaves.

Please discuss the target population, evaluation claim and licensing before adding
a dataset or persona. Use fictional examples unless participants have explicitly
consented to the intended use and redistribution. Do not commit personal source
material, access credentials, participant identifiers, private model weights or raw reports.
Any additional public model artifact needs documented provenance and a privacy review.

Run `python3 -m unittest discover -s tests -v` and `node --check docs/app.js`. New
benchmark behavior should have independent tests for leakage and error handling.
Document the provenance, assumptions, sample sizes and limitations of any new result.
