# Episode Notebook: 2026-06-15-meta-sparse-shaping-001

## Question

Can a small model learn list-transformation reasoning better from a shaped
trace reward than from a sparse final-answer reward, when the prompts, model,
budget, and training config are otherwise matched?

The point of this episode is not to build a difficult benchmark. It is a clean
paired RL probe for the meta-learning corpus: same generated tasks, same Qwen
2B model, same 10-step budget, but different reward surfaces.

## Environment

- Env: `abugoot/meta-sparse-shaping`
- Latest version: `0.1.2`
- Prime Hub: https://app.primeintellect.ai/dashboard/environments/abugoot/meta-sparse-shaping
- Local path: `episodes/2026-06-15-meta-sparse-shaping-001/env`
- Task: apply a sequence of integer-list operations and return JSON with
  intermediate `trace` plus final `answer`
- Core operations: `add`, `subtract`, `multiply`, `reverse`, `rotate_left`,
  `sort_asc`
- Extended operations available but not used in this episode: `sort_desc`,
  `keep_even`, `keep_greater_than`
- Reward modes:
  - `sparse`: same format/schema credit as shaped, but task credit mostly
    comes from exact final-answer correctness.
  - `shaped`: format/schema credit plus partial credit for final-list element
    accuracy and intermediate trace-step accuracy.

The parser accepts valid raw JSON without `<result>` tags with a format penalty.
This was necessary because Qwen often emitted clean JSON without tags; a
stricter v0.1.1 parser produced all-zero base eval rewards and did not provide a
useful learning signal.

## Hypotheses

1. The shaped reward should produce smoother improvement because partial
   answer and trace correctness create nonzero task gradients before exact
   final answers are common.
2. The sparse reward should be noisier: exact final answers are rare at the
   beginning, so the run may mostly learn parseable/schema output.
3. Auxiliary metrics are essential here. Reward alone can hide whether the
   model learned arithmetic, trace structure, or only JSON formatting.

## Local And Hub Checks

Local unit test command:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m pytest episodes/2026-06-15-meta-sparse-shaping-001/env/test_meta_sparse_shaping.py
```

Result:

- `14 passed, 1 skipped` locally for v0.1.2.
- The skipped test is an optional `datasets` compatibility check when the local
  dependency is absent.

Hub versions:

| Version | Content Hash | Notes |
| --- | --- | --- |
| `0.1.0` | `28c17f9b` | First push. Hosted eval failed because `load_environment` returned the abstract `vf.Environment`. |
| `0.1.1` | `9902333e` | Returned `vf.SingleTurnEnv`; hosted eval worked but strict tag parsing made Qwen base eval all-zero. |
| `0.1.2` | `d7496ecb` | Latest. Accepts raw JSON with a format penalty; wheel SHA `e1bbdd53e5f7f7ae6a8624218433e5a0b876cb336cb53255713f63ca006315b7`. |

## Eval Matrix

All evals use 16 examples, 1 rollout/example, temperature `0.7`,
`max_tokens=1024`, Qwen 2B, and `operation_set="core"`.

| Eval | Reward Mode | Model | Seed/Split | Reward | Parseable | Schema Valid | Exact Final | Answer Elem. | Trace Step | Output Tokens | Notes |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| base-train-v012 | sparse | `Qwen/Qwen3.5-2B` | `20260615` train seed | `0.073` | `0.812` | `0.812` | `0.000` | `0.023` | `0.021` | `129.4` | Mostly raw JSON/schema credit. |
| base-heldout-v012 | sparse | `Qwen/Qwen3.5-2B` | `424242` held-out seed | `0.077` | `0.875` | `0.812` | `0.000` | `0.071` | `0.013` | `110.9` | Matched held-out baseline. |
| trained-train-v012 | sparse | `Qwen/Qwen3.5-2B:x5xb8ekg2avb5225722bn9p3` | `20260615` train seed | `0.143` | `1.000` | `1.000` | `0.062` | `0.143` | `0.059` | `135.3` | One exact final answer; otherwise format-dominated. |
| trained-heldout-v012 | sparse | `Qwen/Qwen3.5-2B:x5xb8ekg2avb5225722bn9p3` | `424242` held-out seed | `0.088` | `1.000` | `0.938` | `0.000` | `0.080` | `0.084` | `115.5` | Held-out falls back near format reward. |
| base-train-v012 | shaped | `Qwen/Qwen3.5-2B` | `20260615` train seed | `0.139` | `0.688` | `0.688` | `0.062` | `0.157` | `0.062` | `117.3` | One exact final answer and some partial trace signal. |
| base-heldout-v012 | shaped | `Qwen/Qwen3.5-2B` | `424242` held-out seed | `0.061` | `0.625` | `0.562` | `0.000` | `0.000` | `0.026` | `104.4` | Low held-out baseline; some code-fenced/unparseable output. |
| trained-train-v012 | shaped | `Qwen/Qwen3.5-2B:ks9txahsjh5wkxpnsviewrip` | `20260615` train seed | `0.189` | `1.000` | `1.000` | `0.062` | `0.197` | `0.111` | `143.5` | Improves parseability plus partial answer/trace metrics. |
| trained-heldout-v012 | shaped | `Qwen/Qwen3.5-2B:ks9txahsjh5wkxpnsviewrip` | `424242` held-out seed | `0.182` | `1.000` | `1.000` | `0.062` | `0.156` | `0.126` | `115.6` | Held-out improvement is stronger than sparse. |

The legacy v0.1.1 sparse base eval is retained as a design-bug artifact:
reward, parseable, and schema-valid were all `0.000` because the parser only
accepted tagged JSON.

## Runs

| Run | Mode | Model | Steps | Batch / Rollouts | Max Tokens | Status | Cost | Final Adapter | Reward Read |
| --- | --- | --- | ---: | --- | ---: | --- | ---: | --- | --- |
| `b8vrvfn0pokqu5o5oqtiupf5` | shaped | `Qwen/Qwen3.5-2B` | 10 | 32 / 2 | 1024 | completed | `$0.02` | `ks9txahsjh5wkxpnsviewrip` | step 0 `0.053`, peak step 7 `0.176`, final logged step 9 `0.139` |
| `zli9m502bv8ouga9mt41rumu` | sparse | `Qwen/Qwen3.5-2B` | 10 | 32 / 2 | 1024 | completed | `$0.02` | `x5xb8ekg2avb5225722bn9p3` | step 0 `0.064`, peak step 3 `0.141`, final logged step 9 `0.075` |

Usage:

- Shaped run: `173.59K` tokens, total cost `$0.02`.
- Sparse run: `178.09K` tokens, total cost `$0.02`.
- Combined hosted RL cost for the paired experiment: about `$0.04`.

Training metric snapshots:

| Run | Step | Reward | Parseable | Schema Valid | Exact Final | Answer Elem. | Trace Step | Zero Advantage | Total Tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| shaped | 0 | `0.053` | `0.562` | `0.438` | `0.000` | `0.008` | `0.010` | `0.375` | `0` |
| shaped | 5 | `0.148` | `0.906` | `0.812` | `0.031` | `0.151` | `0.083` | `0.438` | `39,756` |
| shaped | 7 | `0.176` | `0.938` | `0.906` | `0.062` | `0.163` | `0.121` | `0.500` | `56,673` |
| shaped | 9 | `0.139` | `0.969` | `0.969` | `0.000` | `0.118` | `0.088` | `0.438` | `73,631` |
| sparse | 0 | `0.064` | `0.750` | `0.625` | `0.000` | `0.033` | `0.018` | `0.375` | `0` |
| sparse | 3 | `0.141` | `1.000` | `0.938` | `0.062` | `0.108` | `0.057` | `0.875` | `23,344` |
| sparse | 7 | `0.110` | `0.938` | `0.906` | `0.031` | `0.145` | `0.093` | `0.750` | `58,501` |
| sparse | 9 | `0.075` | `0.844` | `0.812` | `0.000` | `0.084` | `0.021` | `0.625` | `75,799` |

## Observations

- The shaped run is the cleaner meta-learning example. It improves held-out
  reward from `0.061` to `0.182`, parseability/schema to `1.000`, and trace
  step accuracy from `0.026` to `0.126`.
- The sparse run mostly learns output structure. Held-out sparse reward moves
  only from `0.077` to `0.088`, with zero exact finals.
- Exact-one-result is `0.000` across these Qwen evals because the model emits
  raw JSON rather than `<result>` tags. The reward intentionally gives raw JSON
  nonzero credit, but this metric should stay visible in any meta-learning
  dataset derived from the run.
- Sparse training had more zero-advantage pressure and a less stable reward
  curve. Its best logged step was early, then reward decayed even as parseable
  output stayed high.
- Both final adapters initially produced or risked transient deployment issues.
  The shaped adapter deployed on retry; the sparse adapter first reported
  `DEPLOY_FAILED` with "Adapter failed to load", then deployed successfully on
  retry. These are recorded as operational notes, not task-difficulty evidence.

## Interpretation

This episode supports the intended contrast: with the same small model and same
cheap budget, shaped rewards expose more learnable structure than sparse final
answer rewards on a multi-step deterministic reasoning task.

The result is not that shaped reward solves the task. Exact final answers are
still rare. The useful signal is that shaped RL moves partial answer and trace
metrics on both train-seed and held-out evals, while sparse RL mostly moves
format/schema metrics and gives a volatile training curve.

For the eventual meta environment, this is a compact example where an agent
should infer that reward design changed the training dynamics more than model,
data, or budget did.

## Next Ideas

- Increase difficulty with `extended` operations, longer operation chains, or
  longer lists once the shaped mode starts solving the core task.
- Run a longer shaped-only probe, for example 30 or 50 steps, to see whether
  exact final answers rise or whether partial trace learning plateaus.
- Add model-size scaling after difficulty is high enough that Qwen 2B remains
  clearly imperfect.
- If format compliance becomes the research target, tighten the raw-JSON
  penalty or add a separate strict-format curriculum. For this episode, raw JSON
  acceptance was the right tradeoff because it prevented all-zero learning.
