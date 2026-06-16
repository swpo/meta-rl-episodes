# Artifacts: 2026-06-16-meta-writing-style-detector-001

## Local Files

| Path | Kind | Notes |
| --- | --- | --- |
| `episodes/2026-06-16-meta-writing-style-detector-001/env/meta_writing_style_detector.py` | environment source | Deterministic book-vs-imitation generator, parser, reward, diagnostics, and Verifiers `load_environment`. |
| `episodes/2026-06-16-meta-writing-style-detector-001/env/test_meta_writing_style_detector.py` | tests | Determinism, split separation, parser behavior, confidence penalties, raw JSON penalty, message coercion, and optional Verifiers load. |
| `episodes/2026-06-16-meta-writing-style-detector-001/env/README.md` | env docs | Task overview, output contract, metrics, and source notes. |
| `episodes/2026-06-16-meta-writing-style-detector-001/env/pyproject.toml` | package metadata | Prime Hub package metadata, version `0.1.0`. |
| `episodes/2026-06-16-meta-writing-style-detector-001/configs/qwen2b_10step_v010_balanced_b32r2.toml` | training config | Initial planned Qwen 2B 10-step hosted RL probe; balanced base eval proved easy. |
| `episodes/2026-06-16-meta-writing-style-detector-001/configs/qwen2b_10step_v010_nearmiss_b32r2.toml` | training config | Completed Qwen 2B 10-step near-miss hosted RL probe. |

## External Sources

| Label | URL | Notes |
| --- | --- | --- |
| Project Gutenberg Alice text | https://www.gutenberg.org/ebooks/11 | Public-domain source for book-derived sentences. |

## Prime Hosted Runs

| Run ID | URL | Config | Status | Notes |
| --- | --- | --- | --- | --- |
| `aarcssz9xy1iknd5h1pnxz1v` | https://app.primeintellect.ai/dashboard/training/aarcssz9xy1iknd5h1pnxz1v | `configs/qwen2b_10step_v010_nearmiss_b32r2.toml` | completed | Qwen 2B 10-step near-miss run. Cost about `$0.01`; reward step 0 `0.664`, step 5 `0.577`, final logged step 9 `0.920`. Final adapter `x9lvrkyyqlo45e4mt5g6538p` deployed. |

## Prime Environment

| Version | Created | Content Hash | Notes |
| --- | --- | --- | --- |
| `0.1.0` | 2026-06-16 15:02 UTC | `b2209327` | Wheel SHA `ccb5b45560a30f26f144daf2fc0fe7f183491623bdafbf5016ecabe0276a2399`. Environment id `bpc7vod0et2twmx7t39xyrnw`; version id `y1ctagjmiac75vec57zizn6u`. |

## Local Evals

Base eval attempts were initially blocked by Prime Inference returning
`503 Authentication service temporarily unavailable` during model validation and
model listing. The same commands succeeded after Prime recovered.

| Eval | Path | Model | Args | Status | Notes |
| --- | --- | --- | --- | --- | --- |
| base-train-balanced-v010 | `evals/base_train_seed20260616_qwen2b_n32_v010/evals/meta-writing-style-detector--Qwen--Qwen3.5-2B/8e243345/results.jsonl` | `Qwen/Qwen3.5-2B` | train seed `20260616`, balanced | completed | Reward `0.755`; label `0.844`; exact tag `0.062`; raw JSON `0.938`. |
| base-heldout-balanced-v010 | `evals/base_heldout_seed424242_qwen2b_n32_v010/evals/meta-writing-style-detector--Qwen--Qwen3.5-2B/3026e1cb/results.jsonl` | `Qwen/Qwen3.5-2B` | heldout seed `424242`, balanced | completed | Reward `0.829`; label `0.906`; exact tag `0.219`; raw JSON `0.781`. |
| base-train-nearmiss-v010 | `evals/base_train_seed20260616_nearmiss_qwen2b_n32_v010/evals/meta-writing-style-detector--Qwen--Qwen3.5-2B/17d71f78/results.jsonl` | `Qwen/Qwen3.5-2B` | train seed `20260616`, near_miss | completed | Reward `0.554`; label `0.594`; exact tag `0.188`; raw JSON `0.812`. |
| base-heldout-nearmiss-v010 | `evals/base_heldout_seed424242_nearmiss_qwen2b_n32_v010/evals/meta-writing-style-detector--Qwen--Qwen3.5-2B/ae7727d2/results.jsonl` | `Qwen/Qwen3.5-2B` | heldout seed `424242`, near_miss | completed | Reward `0.599`; label `0.656`; exact tag `0.094`; raw JSON `0.906`. |
| trained-train-nearmiss-v010 | `evals/run_aarcssz9xy1iknd5h1pnxz1v/trained_train_seed20260616_nearmiss_qwen2b_n32_v010/evals/meta-writing-style-detector--Qwen--Qwen3.5-2B:x9lvrkyyqlo45e4mt5g6538p/6a753603/results.jsonl` | `Qwen/Qwen3.5-2B:x9lvrkyyqlo45e4mt5g6538p` | train seed `20260616`, near_miss | completed | Reward `0.944`; label `0.969`; exact tag `0.938`; raw JSON `0.062`. |
| trained-heldout-nearmiss-v010 | `evals/run_aarcssz9xy1iknd5h1pnxz1v/trained_heldout_seed424242_nearmiss_qwen2b_n32_v010/evals/meta-writing-style-detector--Qwen--Qwen3.5-2B:x9lvrkyyqlo45e4mt5g6538p/a7fab811/results.jsonl` | `Qwen/Qwen3.5-2B:x9lvrkyyqlo45e4mt5g6538p` | heldout seed `424242`, near_miss | completed | Reward `0.911`; label `0.938`; exact tag `0.969`; raw JSON `0.031`. |
| trained-heldout-balanced-v010 | `evals/run_aarcssz9xy1iknd5h1pnxz1v/trained_heldout_seed424242_balanced_qwen2b_n32_v010/evals/meta-writing-style-detector--Qwen--Qwen3.5-2B:x9lvrkyyqlo45e4mt5g6538p/a808faf3/results.jsonl` | `Qwen/Qwen3.5-2B:x9lvrkyyqlo45e4mt5g6538p` | heldout seed `424242`, balanced | completed | Reward `0.981`; label `1.000`; exact tag `1.000`; raw JSON `0.000`. |

## Checkpoints And Adapters

| Run ID | Step | ID | Status | Notes |
| --- | ---: | --- | --- | --- |
| `aarcssz9xy1iknd5h1pnxz1v` | 5 | `wtz2ot0k6x4de7r49blsjre2` | READY checkpoint | Listed by `prime train checkpoints`; size `174,904,272` bytes. |
| `aarcssz9xy1iknd5h1pnxz1v` | 10 | `hr9179ncyudvx3p07n64msea` | UPLOADING checkpoint | Step-specific final checkpoint remained uploading when checked. |
| `aarcssz9xy1iknd5h1pnxz1v` | final | `x9lvrkyyqlo45e4mt5g6538p` | READY adapter, deployed | Step-null final adapter used for trained evals; deployed at `2026-06-16 19:46:45 UTC`. |

## External Links

| Label | URL | Notes |
| --- | --- | --- |
| Prime environment | https://app.primeintellect.ai/dashboard/environments/abugoot/meta-writing-style-detector | `abugoot/meta-writing-style-detector@0.1.0` is latest. |
