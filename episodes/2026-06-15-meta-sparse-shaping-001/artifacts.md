# Artifacts: 2026-06-15-meta-sparse-shaping-001

## Prime Hosted Runs

| Run ID | Dashboard | Config | Status | Notes |
| --- | --- | --- | --- | --- |
| `b8vrvfn0pokqu5o5oqtiupf5` | https://app.primeintellect.ai/dashboard/training/b8vrvfn0pokqu5o5oqtiupf5 | `configs/qwen2b_10step_shaped_v012_core_b32r2.toml` | completed | Shaped 10-step Qwen 2B run. Cost `$0.02`; reward step 0 `0.053`, peak step 7 `0.176`, final logged step 9 `0.139`. Final adapter `ks9txahsjh5wkxpnsviewrip` deployed after retry. |
| `zli9m502bv8ouga9mt41rumu` | https://app.primeintellect.ai/dashboard/training/zli9m502bv8ouga9mt41rumu | `configs/qwen2b_10step_sparse_v012_core_b32r2.toml` | completed | Sparse 10-step Qwen 2B run. Cost `$0.02`; reward step 0 `0.064`, peak step 3 `0.141`, final logged step 9 `0.075`. Final adapter `x5xb8ekg2avb5225722bn9p3` deployed after retry. |

## Prime Environment

| Version | Created | Content Hash | Notes |
| --- | --- | --- | --- |
| `0.1.0` | 2026-06-15 17:01 UTC | `28c17f9b` | First push; hosted eval failed because `load_environment` returned abstract `vf.Environment`. |
| `0.1.1` | 2026-06-15 17:02 UTC | `9902333e` | Fixed `SingleTurnEnv`; strict tag parser made Qwen base eval all-zero. |
| `0.1.2` | 2026-06-15 17:03 UTC | `d7496ecb` | Latest; accepts raw JSON with a format penalty. Wheel SHA `e1bbdd53e5f7f7ae6a8624218433e5a0b876cb336cb53255713f63ca006315b7`. |

## Local Evals

Evals were run through the Prime CLI with `--save-results --skip-upload`. The
durable artifacts are local `metadata.json`, `results.jsonl`, and env log files.

| Eval | Output Path | Model | Env Args | Status | Notes |
| --- | --- | --- | --- | --- | --- |
| base-sparse-v011-design-bug | `evals/base_sparse_seed20260615_qwen2b_n16_v011/evals/meta-sparse-shaping--Qwen--Qwen3.5-2B/24bdf423/results.jsonl` | `Qwen/Qwen3.5-2B` | seed `20260615`, sparse | completed | Legacy strict-parser eval; reward `0.000`, parseable `0.000`. |
| base-sparse-train-v012 | `evals/base_sparse_seed20260615_qwen2b_n16_v012/evals/meta-sparse-shaping--Qwen--Qwen3.5-2B/0c6e23b9/results.jsonl` | `Qwen/Qwen3.5-2B` | seed `20260615`, sparse | completed | Reward `0.073`; parseable `0.812`; exact final `0.000`. |
| base-sparse-heldout-v012 | `evals/base_sparse_seed424242_qwen2b_n16_v012/evals/meta-sparse-shaping--Qwen--Qwen3.5-2B/f33f74c7/results.jsonl` | `Qwen/Qwen3.5-2B` | seed `424242`, sparse | completed | Reward `0.077`; parseable `0.875`; exact final `0.000`. |
| trained-sparse-train-v012 | `evals/run_zli9m502bv8ouga9mt41rumu/trained_sparse_seed20260615_qwen2b_n16_v012/evals/meta-sparse-shaping--Qwen--Qwen3.5-2B:x5xb8ekg2avb5225722bn9p3/2a17b4a3/results.jsonl` | `Qwen/Qwen3.5-2B:x5xb8ekg2avb5225722bn9p3` | seed `20260615`, sparse | completed | Reward `0.143`; parseable `1.000`; exact final `0.062`. |
| trained-sparse-heldout-v012 | `evals/run_zli9m502bv8ouga9mt41rumu/trained_sparse_seed424242_qwen2b_n16_v012/evals/meta-sparse-shaping--Qwen--Qwen3.5-2B:x5xb8ekg2avb5225722bn9p3/1aad874f/results.jsonl` | `Qwen/Qwen3.5-2B:x5xb8ekg2avb5225722bn9p3` | seed `424242`, sparse | completed | Reward `0.088`; parseable `1.000`; exact final `0.000`. |
| base-shaped-train-v012 | `evals/base_shaped_seed20260615_qwen2b_n16_v012/evals/meta-sparse-shaping--Qwen--Qwen3.5-2B/b7b524ef/results.jsonl` | `Qwen/Qwen3.5-2B` | seed `20260615`, shaped | completed | Reward `0.139`; parseable `0.688`; exact final `0.062`. |
| base-shaped-heldout-v012 | `evals/base_shaped_seed424242_qwen2b_n16_v012/evals/meta-sparse-shaping--Qwen--Qwen3.5-2B/f212c237/results.jsonl` | `Qwen/Qwen3.5-2B` | seed `424242`, shaped | completed | Reward `0.061`; parseable `0.625`; exact final `0.000`. |
| trained-shaped-train-v012 | `evals/run_b8vrvfn0pokqu5o5oqtiupf5/trained_shaped_seed20260615_qwen2b_n16_v012/evals/meta-sparse-shaping--Qwen--Qwen3.5-2B:ks9txahsjh5wkxpnsviewrip/d49d2a25/results.jsonl` | `Qwen/Qwen3.5-2B:ks9txahsjh5wkxpnsviewrip` | seed `20260615`, shaped | completed | Reward `0.189`; parseable `1.000`; exact final `0.062`; trace step accuracy `0.111`. |
| trained-shaped-heldout-v012 | `evals/run_b8vrvfn0pokqu5o5oqtiupf5/trained_shaped_seed424242_qwen2b_n16_v012/evals/meta-sparse-shaping--Qwen--Qwen3.5-2B:ks9txahsjh5wkxpnsviewrip/c75ea94d/results.jsonl` | `Qwen/Qwen3.5-2B:ks9txahsjh5wkxpnsviewrip` | seed `424242`, shaped | completed | Reward `0.182`; parseable `1.000`; exact final `0.062`; trace step accuracy `0.126`. |

## Checkpoints And Deployments

| Run ID | Step | ID | Status | Notes |
| --- | ---: | --- | --- | --- |
| `b8vrvfn0pokqu5o5oqtiupf5` | 5 | `mzyxmpnff6s25eevu6zv14b4` | READY checkpoint | Listed by `prime rl checkpoints`; size `166.8 MB`. |
| `b8vrvfn0pokqu5o5oqtiupf5` | final | `ks9txahsjh5wkxpnsviewrip` | READY adapter, deployed | Used for shaped trained evals; deployed at `2026-06-15 17:15:04 UTC`. |
| `b8vrvfn0pokqu5o5oqtiupf5` | 9, 10 | `f2op0whf536jh0k5hldf9u4t`, `dcc9rmi6wpu26a95ifvo799p` | UPLOADING adapters | Step-specific artifacts were still uploading when checked. |
| `zli9m502bv8ouga9mt41rumu` | 5 | `hymwd2a4sel3dbpjzls5izrr` | UPLOADING checkpoint | Step checkpoint was still uploading when checked. |
| `zli9m502bv8ouga9mt41rumu` | final | `x5xb8ekg2avb5225722bn9p3` | READY adapter, deployed | First deploy attempt reported adapter load failure; retry deployed at `2026-06-15 17:19:34 UTC`. |

## Local Files

| Path | Kind | Notes |
| --- | --- | --- |
| `episodes/2026-06-15-meta-sparse-shaping-001/env/meta_sparse_shaping.py` | environment source | Deterministic list-transform generator, parser, sparse/shaped scoring, diagnostics, and Verifiers `load_environment`. |
| `episodes/2026-06-15-meta-sparse-shaping-001/env/test_meta_sparse_shaping.py` | tests | Operation semantics, deterministic generation, raw-JSON penalty, sparse-vs-shaped reward checks, anti-stuffing, message coercion, malformed output, and Arrow compatibility. |
| `episodes/2026-06-15-meta-sparse-shaping-001/env/README.md` | env docs | Usage, reward modes, operation sets, and recommended first probes. |
| `episodes/2026-06-15-meta-sparse-shaping-001/env/pyproject.toml` | package metadata | Prime Hub package metadata, version `0.1.2`. |
| `episodes/2026-06-15-meta-sparse-shaping-001/configs/qwen2b_10step_sparse_v012_core_b32r2.toml` | training config | Sparse matched 10-step run. |
| `episodes/2026-06-15-meta-sparse-shaping-001/configs/qwen2b_10step_shaped_v012_core_b32r2.toml` | training config | Shaped matched 10-step run. |

## External Links

| Label | URL | Notes |
| --- | --- | --- |
| Prime environment | https://app.primeintellect.ai/dashboard/environments/abugoot/meta-sparse-shaping | `abugoot/meta-sparse-shaping@0.1.2` is latest. |
| Shaped run | https://app.primeintellect.ai/dashboard/training/b8vrvfn0pokqu5o5oqtiupf5 | Completed 10-step shaped run. |
| Sparse run | https://app.primeintellect.ai/dashboard/training/zli9m502bv8ouga9mt41rumu | Completed 10-step sparse run. |
