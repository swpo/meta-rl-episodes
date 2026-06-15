# Artifacts: 2026-06-15-meta-tool-coherence-001

## Prime Hosted Runs

| Run ID | Dashboard | Config | Status | Notes |
| --- | --- | --- | --- | --- |
| `dd7y5e6kzktleo4r29jqu8dz` | https://app.primeintellect.ai/dashboard/training/dd7y5e6kzktleo4r29jqu8dz | `configs/qwen2b_10step_tools_v011_b32r2.toml` | completed | Qwen 2B 10-step tool-coherence run. Cost `$0.04`; reward step 0 `0.110`, step 5 `0.362`, final logged step 9 `0.271`. Final adapter `nevehofo32ab5zm5f9ws1v77`. |

## Prime Environment

| Version | Created | Content Hash | Notes |
| --- | --- | --- | --- |
| `0.1.0` | 2026-06-15 19:11 UTC | `b08cbd4e` | First push. Wheel SHA `1361503683887e23007467accd1f4c66eb4b5f0974119cd107cabce4217c81a7`. Base eval exposed undercounted repeated tool calls. |
| `0.1.1` | 2026-06-15 19:15 UTC | `b37200bf` | Latest. Wheel SHA `e33352fd7d22d2ac1d98e7b4c5187b29c15e035d1eca384fd4550476c1c8d9fd`. Counts assistant tool-call attempts. |

## Local Evals

Evals were run through the Prime CLI with `--save-results --skip-upload`. The
durable artifacts are local `metadata.json`, `results.jsonl`, and env log files.

| Eval | Output Path | Model | Env Args | Status | Notes |
| --- | --- | --- | --- | --- | --- |
| base-train-v010 | `evals/base_tools_seed20260615_qwen2b_n32_v010/evals/meta-tool-coherence--Qwen--Qwen3.5-2B/5d2d3fc4/results.jsonl` | `Qwen/Qwen3.5-2B` | seed `20260615`, tools, v0.1.0 | completed | Reward `0.096`; parseable `0.156`; tool_call_count metric undercounted repeated assistant calls. |
| base-train-v011 | `evals/base_tools_seed20260615_qwen2b_n32_v011/evals/meta-tool-coherence--Qwen--Qwen3.5-2B/c8f46ae2/results.jsonl` | `Qwen/Qwen3.5-2B` | seed `20260615`, tools, v0.1.1 | completed | Reward `0.083`; parseable `0.156`; repeated tool calls `0.844`; tool policy match `0.062`. |
| base-heldout-v011 | `evals/base_tools_seed424242_qwen2b_n32_v011/evals/meta-tool-coherence--Qwen--Qwen3.5-2B/a62641a4/results.jsonl` | `Qwen/Qwen3.5-2B` | seed `424242`, tools, v0.1.1 | completed | Reward `0.078`; parseable `0.125`; repeated tool calls `0.875`; tool policy match `0.062`. |
| trained-train-v011 | `evals/run_dd7y5e6kzktleo4r29jqu8dz/trained_tools_seed20260615_qwen2b_n32_v011/evals/meta-tool-coherence--Qwen--Qwen3.5-2B:nevehofo32ab5zm5f9ws1v77/059af072/results.jsonl` | `Qwen/Qwen3.5-2B:nevehofo32ab5zm5f9ws1v77` | seed `20260615`, tools, v0.1.1 | completed | Reward `0.431`; parseable/schema `1.000`; tool calls `0.000`; answer_exact `0.062`. |
| trained-heldout-v011 | `evals/run_dd7y5e6kzktleo4r29jqu8dz/trained_tools_seed424242_qwen2b_n32_v011/evals/meta-tool-coherence--Qwen--Qwen3.5-2B:nevehofo32ab5zm5f9ws1v77/91f11912/results.jsonl` | `Qwen/Qwen3.5-2B:nevehofo32ab5zm5f9ws1v77` | seed `424242`, tools, v0.1.1 | completed | Reward `0.443`; parseable `0.969`; tool calls `0.031`; missed recommended tool `0.375`; answer_exact `0.094`. |

## Checkpoints And Deployments

| Run ID | Step | ID | Status | Notes |
| --- | ---: | --- | --- | --- |
| `dd7y5e6kzktleo4r29jqu8dz` | 5 | `q30p8ns5k38vc1gkqgt9tsfh` | READY checkpoint | Listed by `prime train checkpoints`; size `166.8 MB`. |
| `dd7y5e6kzktleo4r29jqu8dz` | final | `nevehofo32ab5zm5f9ws1v77` | READY adapter, deployed | Used for trained evals; deployed at `2026-06-15 19:20:34 UTC`. |
| `dd7y5e6kzktleo4r29jqu8dz` | 8, 9 | `v3hu3jznafzq3acxxgq0caxb`, `e0431qp0oqbpdw4de1qxd0nd` | UPLOADING adapters | Step-specific adapters were still uploading when checked. |

## Local Files

| Path | Kind | Notes |
| --- | --- | --- |
| `episodes/2026-06-15-meta-tool-coherence-001/env/meta_tool_coherence.py` | environment source | Deterministic task generator, lookup tool, parser, scoring, diagnostics, and Verifiers `load_environment`. |
| `episodes/2026-06-15-meta-tool-coherence-001/env/test_meta_tool_coherence.py` | tests | Deterministic generation, lookup semantics, parser, scoring, tool-policy penalties, stale tool answers, raw tool dumps, malformed output, and message coercion. |
| `episodes/2026-06-15-meta-tool-coherence-001/env/README.md` | env docs | Task family overview, tool contract, metrics, and intended first probe. |
| `episodes/2026-06-15-meta-tool-coherence-001/env/pyproject.toml` | package metadata | Prime Hub package metadata, version `0.1.1`. |
| `episodes/2026-06-15-meta-tool-coherence-001/configs/qwen2b_10step_tools_v011_b32r2.toml` | training config | Qwen 2B 10-step hosted RL run. |

## External Links

| Label | URL | Notes |
| --- | --- | --- |
| Prime environment | https://app.primeintellect.ai/dashboard/environments/abugoot/meta-tool-coherence | `abugoot/meta-tool-coherence@0.1.1` is latest. |
| RL run | https://app.primeintellect.ai/dashboard/training/dd7y5e6kzktleo4r29jqu8dz | Completed 10-step Qwen 2B run. |
