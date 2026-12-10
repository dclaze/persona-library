# Dataset readiness: human navigation is not a personality label

A focused inspection on 2026-12-10 examined the public
[Mind2Web dataset card](https://huggingface.co/datasets/osunlp/Mind2Web) and the
`train_10.json` shard. That file contained nine task records with task/website
metadata and action sequences; in the inspected records, the top-level schema did
not provide a participant identifier. The dataset card describes the dataset as
CC BY 4.0 and research-oriented. Check the current card, source-site rights,
privacy terms and original study documentation before reuse.

The absence of a participant field in this inspected shard means one cannot
honestly declare the tasks to be nine independent people or enforce this project's
participant-separated holdout from those records alone. Website demonstrations
can assess action/task performance; they do not automatically tell us a user's
values, consent to personality modeling, or behavioral group membership. The
inspected source material is not redistributed in this repository, and no result
on it is claimed here.

## Next candidate datasets

- [Mind2Web](https://github.com/OSU-NLP-Group/Mind2Web): useful action traces and
  cross-task/site/domain splits; investigate participant-level metadata and raw
  website content restrictions before a people-separated persona study.
- [AndroidControl](https://github.com/google-research/google-research/tree/master/android_control):
  human demonstrations on mobile apps; check episode grouping, subjects, consent,
  and screenshots separately from the benchmark code license.
- [Android in the Wild](https://github.com/google-research/google-research/tree/master/android_in_the_wild):
  mobile task traces; assess author IDs and permission before interpreting individual
  differences.
- [WebLINX](https://github.com/McGill-NLP/weblinx): browser interactions and
  dialogue; audit collection, licenses and split details for the intended use.

A dataset qualifies for the first human-persona benchmark only when its allowed
purpose and provenance are understood, the relevant profile is built without test
answers, participant grouping is trustworthy, and held-out actions actually measure
the selected claim. If these conditions cannot be established, report a narrower
navigation benchmark or collect a consented study; do not manufacture person IDs.
