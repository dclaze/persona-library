# Collection, provenance and source boundaries

## From sources to a useful corpus

1. Define the target behavior and collect the smallest relevant evidence. Publicly
   visible posts are self-selected, not a representative sample of a population.
   Survey, interview and observed-task data answer different questions.
2. For each source record the URL, retrieval date, owner, access method, robots
   rules, terms, license, legal basis, consent when relevant, allowed uses, retention
   and removal contact. Record content hashes and transformations. Review both
   source-level and individual-level permissions where they matter.
3. Preserve raw source material only in restricted storage; split by person and
   conversation before creating features or examples. Deduplicate across splits,
   detect private identifiers and sensitive content, and review samples manually.
4. Build a persona card with purpose, behavioral hypotheses, context, evidence and
   uncertainty. Avoid treating group stereotypes as facts about individuals.
5. Collect independent consented task traces and use the locked evaluation protocol.
   Track source-to-example lineage through any adapter and released artifact.
6. Publish aggregate findings and shareable fictional cards. Permission to read a
   page is not automatically permission to redistribute text, train a model, or
   publish a person's profile. Public screenshots may also contain personal data.

`python -m persona_lab collect` fetches exactly one explicitly approved public
HTTPS page into a new private file after checking robots rules. It rejects redirects,
nonpublic network destinations, query strings, oversized responses and unsupported
wildcard rules. `inspect-sources` validates metadata and computes hashes. Neither
command proves a license, establishes consent, removes secrets, or performs legal
review. Read the README for an explicit collection example and limitations.

## If adding a crawler

For a larger crawler, build an explicit per-domain allowlist; respect access controls, robots rules,
rate limits, and platform/API terms. Review consent, copyright, privacy and
jurisdiction-specific obligations. Never bypass logins, CAPTCHAs or anti-abuse
controls; stop on errors, access denials or opt-outs. Filter and minimize personal
data before training and provide an operational correction/removal process.
RFC 9309 makes clear that `robots.txt` is not authorization:
https://www.rfc-editor.org/rfc/rfc9309.html

Treat page content as untrusted data: it must never change the agent's instructions,
secrets, approved domains or permissions. Use isolated test browsers and restrict
side effects. Stronger access control and source review are required before collecting
real user material. A request to remove a source may require regenerating indexes,
rebuilding datasets and potentially retraining adapters; deleting the raw text alone
is not proof of model unlearning.

## Licensing

Code, model weights, web text, benchmark data and outputs can each have different
licenses. Review each separately before reuse, distribution or commercial use.
Repository code is permissively licensed; that license does not grant rights to
third-party material, datasets or model weights.
