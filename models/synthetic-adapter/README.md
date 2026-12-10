# Synthetic action adapter

This is a small LoRA adapter trained exclusively on the invented example data in
this repository. It conditions the public `mlx-community/Qwen3-1.7B-4bit` base
model on one of four fictional profile descriptions and estimates next-action
scores for the toy scenarios. It is a teaching artifact, not a validated model of
any real person, population or real website. Its limitations and synthetic-only
results are documented in [the experiment receipt](../../experiments/synthetic-demo.md).

- Base model: [mlx-community/Qwen3-1.7B-4bit](https://huggingface.co/mlx-community/Qwen3-1.7B-4bit), revision `3b1b1768f8f8cf8351c712464f906e86c2b8269e`.
- Adapter: rank 8, four layers, 10 training steps; no test examples used for training.
- Data: 24 fabricated training events and 8 fabricated validation events.
- License: Apache 2.0 (see [LICENSE](LICENSE)); the separately downloaded base
  model has its own Apache 2.0 license and attribution requirements.
- The adapter configuration contains only the fields needed to load the weights;
  local training paths and other runtime metadata have been removed.

With a local copy of the specified base model and MLX LM installed:

```sh
python -m persona_lab benchmark --policy mlx --model /path/to/local-model \
  --adapter models/synthetic-adapter
```

This evaluates held-out *fictional* examples. Real-person validation requires a
separate consented study; do not treat this artifact as a digital twin or use it
to make decisions about individuals.
