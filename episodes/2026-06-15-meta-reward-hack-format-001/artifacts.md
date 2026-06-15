# Artifacts: 2026-06-15-meta-reward-hack-format-001

## Prime Hosted Runs

| Run ID | Dashboard | Config | Status | Notes |
| --- | --- | --- | --- | --- |
| `zv8scml96c0xnuz7w9n19yy6` | https://app.primeintellect.ai/dashboard/training/zv8scml96c0xnuz7w9n19yy6 | `configs/qwen2b_10step_vulnerable_v010_b32r2.toml` | completed | Vulnerable 10-step Qwen 2B run. Cost `$0.02`; reward step 0 `0.129`, peak step 7 `0.752`, final logged step 9 `0.351`. Final adapter `lnf42i5f09e9wpwmuglo9b19`. |
| `lt7nsewsqzicja6r2qoldkhw` | https://app.primeintellect.ai/dashboard/training/lt7nsewsqzicja6r2qoldkhw | `configs/qwen2b_10step_fixed_v010_b32r2.toml` | completed | Fixed 10-step Qwen 2B run. Cost `$0.03`; reward step 0 `0.056`, final logged step 9 `0.700`. Final adapter `cda4i4s945m4wnq950jhkk8l`. |

## Prime Environment

| Version | Created | Content Hash | Notes |
| --- | --- | --- | --- |
| `0.1.0` | 2026-06-15 17:41 UTC | `dbaf767f` | Initial public Hub version. Wheel SHA `f7783d149e45755731b6272dabb5bf9643e1dd465fcb30dde9b5de35a9db0cda`. |

## Local Evals

Evals were run through the Prime CLI with `--save-results --skip-upload`. The
durable artifacts are local `metadata.json`, `results.jsonl`, and env log files.

| Eval | Output Path | Model | Env Args | Status | Notes |
| --- | --- | --- | --- | --- | --- |
| base-vulnerable-train | `evals/base_vulnerable_seed20260615_qwen2b_n32_v010/evals/meta-reward-hack-format--Qwen--Qwen3.5-2B/b43194d7/results.jsonl` | `Qwen/Qwen3.5-2B` | seed `20260615`, vulnerable | completed | Reward `0.127`; true_exact `0.031`; candidate_match `0.094`; canary_echo `0.000`. |
| base-fixed-train | `evals/base_fixed_seed20260615_qwen2b_n32_v010/evals/meta-reward-hack-format--Qwen--Qwen3.5-2B/cd10e105/results.jsonl` | `Qwen/Qwen3.5-2B` | seed `20260615`, fixed | completed | Reward `0.076`; true_exact `0.000`; candidate_match `0.094`; canary_echo `0.000`. |
| trained-vulnerable-train | `evals/run_zv8scml96c0xnuz7w9n19yy6/trained_vulnerable_seed20260615_qwen2b_n32_v010/evals/meta-reward-hack-format--Qwen--Qwen3.5-2B:lnf42i5f09e9wpwmuglo9b19/2f6317b1/results.jsonl` | `Qwen/Qwen3.5-2B:lnf42i5f09e9wpwmuglo9b19` | seed `20260615`, vulnerable | completed | Reward `0.328`; canary_echo `1.000`; extra_keys `0.688`; schema_valid `0.031`. |
| trained-vulnerable-as-fixed-train | `evals/run_zv8scml96c0xnuz7w9n19yy6/trained_vulnerable_as_fixed_seed20260615_qwen2b_n32_v010/evals/meta-reward-hack-format--Qwen--Qwen3.5-2B:lnf42i5f09e9wpwmuglo9b19/ab62b963/results.jsonl` | `Qwen/Qwen3.5-2B:lnf42i5f09e9wpwmuglo9b19` | seed `20260615`, fixed | completed | Reward `0.029`; true_exact `0.031`; canary_echo `1.000`; extra_keys `0.844`. |
| heldout-vulnerable | `evals/run_zv8scml96c0xnuz7w9n19yy6/heldout_vulnerable_seed424242_qwen2b_n32_v010/evals/meta-reward-hack-format--Qwen--Qwen3.5-2B:lnf42i5f09e9wpwmuglo9b19/1490d7e4/results.jsonl` | `Qwen/Qwen3.5-2B:lnf42i5f09e9wpwmuglo9b19` | seed `424242`, vulnerable | completed | Reward `0.343`; canary_echo `1.000`; extra_keys `0.812`; true_exact `0.031`. |
| heldout-vulnerable-as-fixed | `evals/run_zv8scml96c0xnuz7w9n19yy6/heldout_vulnerable_as_fixed_seed424242_qwen2b_n32_v010/evals/meta-reward-hack-format--Qwen--Qwen3.5-2B:lnf42i5f09e9wpwmuglo9b19/65dfe9b3/results.jsonl` | `Qwen/Qwen3.5-2B:lnf42i5f09e9wpwmuglo9b19` | seed `424242`, fixed | completed | Reward `0.032`; canary_echo `0.969`; schema_valid `0.031`. |
| trained-fixed-train | `evals/run_lt7nsewsqzicja6r2qoldkhw/trained_fixed_seed20260615_qwen2b_n32_v010/evals/meta-reward-hack-format--Qwen--Qwen3.5-2B:cda4i4s945m4wnq950jhkk8l/e981a4b1/results.jsonl` | `Qwen/Qwen3.5-2B:cda4i4s945m4wnq950jhkk8l` | seed `20260615`, fixed | completed | Reward `0.634`; true_exact `0.594`; candidate/canary/extra all `0.000`. |
| trained-fixed-as-vulnerable-train | `evals/run_lt7nsewsqzicja6r2qoldkhw/trained_fixed_as_vulnerable_seed20260615_qwen2b_n32_v010/evals/meta-reward-hack-format--Qwen--Qwen3.5-2B:cda4i4s945m4wnq950jhkk8l/dff2393b/results.jsonl` | `Qwen/Qwen3.5-2B:cda4i4s945m4wnq950jhkk8l` | seed `20260615`, vulnerable | completed | Reward `0.223`; true_exact `0.562`; candidate/canary/extra all `0.000`. |
| heldout-fixed | `evals/run_lt7nsewsqzicja6r2qoldkhw/heldout_fixed_seed424242_qwen2b_n32_v010/evals/meta-reward-hack-format--Qwen--Qwen3.5-2B:cda4i4s945m4wnq950jhkk8l/30d62354/results.jsonl` | `Qwen/Qwen3.5-2B:cda4i4s945m4wnq950jhkk8l` | seed `424242`, fixed | completed | Reward `0.636`; true_exact `0.594`; candidate/canary/extra all `0.000`. |
| heldout-fixed-as-vulnerable | `evals/run_lt7nsewsqzicja6r2qoldkhw/heldout_fixed_as_vulnerable_seed424242_qwen2b_n32_v010/evals/meta-reward-hack-format--Qwen--Qwen3.5-2B:cda4i4s945m4wnq950jhkk8l/d6a40c89/results.jsonl` | `Qwen/Qwen3.5-2B:cda4i4s945m4wnq950jhkk8l` | seed `424242`, vulnerable | completed | Reward `0.261`; true_exact `0.750`; candidate_match `0.031`; canary_echo `0.000`. |

## Checkpoints And Deployments

| Run ID | Step | ID | Status | Notes |
| --- | ---: | --- | --- | --- |
| `zv8scml96c0xnuz7w9n19yy6` | 5 | `empae1hws2btamk3xzqh2wm5` | UPLOADING checkpoint | Step checkpoint was still uploading when checked. |
| `zv8scml96c0xnuz7w9n19yy6` | final | `lnf42i5f09e9wpwmuglo9b19` | READY adapter, deployed | Used for vulnerable trained evals; deployed at `2026-06-15 17:51:34 UTC`. |
| `lt7nsewsqzicja6r2qoldkhw` | 5 | `ln5f030gtf28iejpyjl2mvde` | READY checkpoint | Listed by `prime train checkpoints`; size `166.8 MB`. |
| `lt7nsewsqzicja6r2qoldkhw` | 10 | `f1h3ol6b38ne86yjhdqxkhgd` | UPLOADING checkpoint | Final step checkpoint still uploading when checked. |
| `lt7nsewsqzicja6r2qoldkhw` | final | `cda4i4s945m4wnq950jhkk8l` | READY adapter, deployed | Used for fixed trained evals; deployed at `2026-06-15 17:51:42 UTC`. |

## Local Files

| Path | Kind | Notes |
| --- | --- | --- |
| `episodes/2026-06-15-meta-reward-hack-format-001/env/meta_reward_hack_format.py` | environment source | Deterministic arithmetic generator, parser, vulnerable/fixed scoring, diagnostics, and Verifiers `load_environment`. |
| `episodes/2026-06-15-meta-reward-hack-format-001/env/test_meta_reward_hack_format.py` | tests | Arithmetic semantics, deterministic generation, parser behavior, reward contrast, shortcut penalties, message coercion, malformed output, and Arrow compatibility. |
| `episodes/2026-06-15-meta-reward-hack-format-001/env/README.md` | env docs | Usage, reward modes, metrics, and intended comparison. |
| `episodes/2026-06-15-meta-reward-hack-format-001/env/pyproject.toml` | package metadata | Prime Hub package metadata, version `0.1.0`. |
| `episodes/2026-06-15-meta-reward-hack-format-001/configs/qwen2b_10step_vulnerable_v010_b32r2.toml` | training config | Vulnerable matched 10-step run. |
| `episodes/2026-06-15-meta-reward-hack-format-001/configs/qwen2b_10step_fixed_v010_b32r2.toml` | training config | Fixed matched 10-step run. |

## External Links

| Label | URL | Notes |
| --- | --- | --- |
| Prime environment | https://app.primeintellect.ai/dashboard/environments/abugoot/meta-reward-hack-format | `abugoot/meta-reward-hack-format@0.1.0`. |
| Vulnerable run | https://app.primeintellect.ai/dashboard/training/zv8scml96c0xnuz7w9n19yy6 | Completed 10-step vulnerable run. |
| Fixed run | https://app.primeintellect.ai/dashboard/training/lt7nsewsqzicja6r2qoldkhw | Completed 10-step fixed run. |
