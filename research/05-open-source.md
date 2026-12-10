# Open-source landscape

Checked 2026-12-10. Verify current versions, licenses, hosted-service settings and
dataset/model terms before installing or redistributing. A tool's license does not
license its example data, model weights, or third-party sites.

| Project | Best for | Caveat |
|---|---|---|
| [MLX LM](https://github.com/ml-explore/mlx-lm) | Local Apple-silicon model inference and fine-tuning | Hardware/platform specific; model weights have separate terms. |
| [Hugging Face Transformers](https://github.com/huggingface/transformers) | General model loading and training | Compute and weight license vary by model. |
| [PEFT](https://github.com/huggingface/peft) | LoRA and other parameter-efficient adaptation | A trained adapter still needs independent behavioral evaluation. |
| [TRL](https://github.com/huggingface/trl) | Supervised and preference-based post-training | Check model, data and compute setup. |
| [Datasets](https://github.com/huggingface/datasets) | Versioned data loading and transforms | Dataset privacy, provenance and redistribution vary. |
| [Stanford generative agents](https://github.com/joonspk-research/generative_agents) | Memory/planning sandbox from the paper | A convincing agent is not automatically a faithful human simulation. |
| [GenAgents](https://github.com/StanfordHCI/genagents) | Research agent architecture | Model/API requirements and access terms apply. |
| [BrowserGym](https://github.com/ServiceNow/BrowserGym) | Isolated browser-agent observations/actions and benchmark interface | Benchmark environments can require substantial setup and have separate terms. |
| [AgentLab](https://github.com/ServiceNow/AgentLab) | BrowserGym experiment orchestration | Task success does not prove human behavioral fidelity. |
| [WebArena](https://github.com/web-arena-x/webarena) | Reproducible web tasks with functional correctness | Setup is nontrivial; evaluate personality separately. |
| [Mind2Web](https://github.com/OSU-NLP-Group/Mind2Web) | Human web navigation demonstrations | Human task demonstrations do not automatically label personas. |
| [AndroidControl](https://github.com/google-research/google-research/tree/master/android_control) | Human mobile UI demonstrations | Verify dataset terms and what demographic data is actually available. |
| [Promptfoo](https://github.com/promptfoo/promptfoo) | Repeatable prompt and model test matrices | Rubrics and judge quality still need human validation. |
| [Phoenix](https://github.com/Arize-ai/phoenix) | Experiment tracing and deterministic/LLM evals | Version and hosting choices affect privacy. |
| [Ragas](https://github.com/vibrantlabsai/ragas) | Retrieval and generation evaluation | Retrieval metrics are not proxies for persona fidelity. |

## Suggested build order

Run the no-dependency simulator and baselines here; use MLX LM for a local model on
Apple silicon; collect consented behavior on a toy site; compare against held-out
people. Then add BrowserGym and a separate trajectory analysis if real browser
behavior is needed. Add LoRA/TRL only after a prompt/retrieval baseline and labeled
independent tests. This repository does not bundle those external packages or data.
