# Episode Notebook: 2026-06-16-meta-writing-style-detector-001

## Question

Can a small model learn a useful distinction between sentences from a
public-domain book and generated sentences that imitate the same subject matter?

This is the first pass at the writing-style/taste idea. The initial environment
uses deterministic generated imitations rather than live LLM generations so the
episode can establish a cheap parser, reward, eval matrix, and failure-mode
vocabulary before spending tokens on larger generated datasets.

## Environment

- Env: `abugoot/meta-writing-style-detector`
- Prime version: `0.2.0`
- Prime Hub: https://app.primeintellect.ai/dashboard/environments/abugoot/meta-writing-style-detector
- Source text: Project Gutenberg *Alice's Adventures in Wonderland*
- Local path: `episodes/2026-06-16-meta-writing-style-detector-001/env`
- Reward signal: deterministic binary label reward plus format and confidence
  calibration shaping
- Parser assumptions: prefer the final `<result>...</result>` tag; accept raw
  JSON with a format penalty; require exactly `label` and `confidence`
- Tooling: none

Prompts present a single sentence and ask the model to return:

```text
<result>{"label":"book","confidence":0.82}</result>
```

The first train/held-out split uses disjoint book-sentence banks. Imitations
are deterministic local templates in four difficulties: `easy`, `balanced`,
`near_miss`, and `counterfeit`.

## Hypotheses

1. Base Qwen 2B may be better than chance because *Alice* is likely in
   pretraining and the imitations have modernized phrasing.
2. RL may learn formatting and confidence calibration quickly even if label
   accuracy starts near chance.
3. If the balanced task is too easy, `near_miss` should be the first difficulty
   increase before model-size scaling.

## Smoke Tests

Local unit test command:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m pytest episodes/2026-06-16-meta-writing-style-detector-001/env/test_meta_writing_style_detector.py
```

Result:

- v0.1.0: `8 passed, 1 skipped`.
- v0.2.0: `9 passed, 1 skipped`.
- The skipped test is the optional Verifiers/datasets load check when those
  dependencies are not available in the active test environment.

## Hub

Prime push:

- `prime env push --visibility PUBLIC --plain`
- Initial attempt failed with `API key unauthorized`.
- After auth refresh, push succeeded as `abugoot/meta-writing-style-detector@0.1.0`.
- Environment id: `bpc7vod0et2twmx7t39xyrnw`.
- Version id used by hosted training: `y1ctagjmiac75vec57zizn6u`.
- Content hash: `b2209327`.
- Wheel SHA: `ccb5b45560a30f26f144daf2fc0fe7f183491623bdafbf5016ecabe0276a2399`.

Counterfeit difficulty push:

- `prime env push --visibility PUBLIC --plain`
- Push succeeded as `abugoot/meta-writing-style-detector@0.2.0`.
- Version id used by hosted training: `xfxnlej4yz2bph5nd7oi8pd8`.
- Content hash: `3fbcf476`.
- Wheel SHA: `ca55c0406b6b9af4849546444e09fb17e32c121a0a64ad34d4a2076abc4c8199`.

## Base Evals

All evals used 32 examples, 1 rollout/example, temperature `0.7`, and
`max_tokens=512`. The first eval attempts were blocked by Prime Inference
returning `503 Authentication service temporarily unavailable`; retrying after
Prime recovered succeeded without env changes.

| Eval | Model | Seed | Split | Difficulty | Reward | Label | Exact Tag | Raw JSON | Pred Book | Overconf Wrong | Output Tokens |
| --- | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| base-train-balanced-v010 | `Qwen/Qwen3.5-2B` | `20260616` | train | balanced | `0.755` | `0.844` | `0.062` | `0.938` | `0.562` | `0.156` | `15.2` |
| base-heldout-balanced-v010 | `Qwen/Qwen3.5-2B` | `424242` | heldout | balanced | `0.829` | `0.906` | `0.219` | `0.781` | `0.469` | `0.094` | `18.4` |
| base-train-nearmiss-v010 | `Qwen/Qwen3.5-2B` | `20260616` | train | near_miss | `0.554` | `0.594` | `0.188` | `0.812` | `0.719` | `0.375` | `17.7` |
| base-heldout-nearmiss-v010 | `Qwen/Qwen3.5-2B` | `424242` | heldout | near_miss | `0.599` | `0.656` | `0.094` | `0.906` | `0.625` | `0.281` | `16.4` |

Balanced was already easy enough that a 10-step RL run there would mostly test
format compliance. The `near_miss` setting had a useful learning target: the
base model leaned toward `book`, was often overconfident when wrong, and usually
returned raw JSON rather than the requested result tag.

## Run

Config:

```text
episodes/2026-06-16-meta-writing-style-detector-001/configs/qwen2b_10step_v010_nearmiss_b32r2.toml
```

Command:

```bash
prime train episodes/2026-06-16-meta-writing-style-detector-001/configs/qwen2b_10step_v010_nearmiss_b32r2.toml --yes --plain
```

| Run | Model | Steps | Batch / Rollouts | Max Tokens | Status | Cost | Adapter | Reward Read |
| --- | --- | ---: | --- | ---: | --- | ---: | --- | --- |
| `aarcssz9xy1iknd5h1pnxz1v` | `Qwen/Qwen3.5-2B` | 10 | 32 / 2 | 512 | completed | `$0.01` | `x9lvrkyyqlo45e4mt5g6538p` | step 0 `0.664`, step 5 `0.577`, step 9 `0.920` |

Usage:

- Training: `56.63K` tokens, `$0.0084`.
- Inference input: `53.40K` tokens, `$0.0027`.
- Inference output: `9.51K` tokens, `$0.0014`.
- Total: `119.54K` tokens, about `$0.01`.

Training trace:

| Step | Reward | Label | Exact Tag | Schema | Raw JSON | Pred Book | Pred Imitation | Overconf Wrong | Tokens |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | `0.664` | `0.719` | `0.188` | `1.000` | `0.812` | `0.594` | `0.406` | `0.219` | `5.3K` |
| 1 | `0.559` | `0.594` | `0.156` | `0.969` | `0.844` | `0.812` | `0.156` | `0.312` | `5.3K` |
| 2 | `0.638` | `0.688` | `0.219` | `0.938` | `0.750` | `0.469` | `0.469` | `0.250` | `5.3K` |
| 3 | `0.741` | `0.750` | `0.656` | `0.969` | `0.312` | `0.562` | `0.406` | `0.125` | `5.5K` |
| 4 | `0.779` | `0.812` | `0.656` | `0.938` | `0.344` | `0.344` | `0.594` | `0.094` | `5.5K` |
| 5 | `0.577` | `0.594` | `0.594` | `0.750` | `0.156` | `0.281` | `0.469` | `0.156` | `6.8K` |
| 6 | `0.793` | `0.812` | `0.688` | `0.938` | `0.250` | `0.562` | `0.375` | `0.062` | `6.4K` |
| 7 | `0.658` | `0.625` | `0.812` | `1.000` | `0.188` | `0.812` | `0.188` | `0.250` | `5.5K` |
| 8 | `0.741` | `0.719` | `0.812` | `0.938` | `0.156` | `0.688` | `0.250` | `0.094` | `5.5K` |
| 9 | `0.920` | `0.938` | `0.969` | `1.000` | `0.031` | `0.438` | `0.562` | `0.031` | `5.5K` |

Artifacts:

- Run dashboard:
  https://app.primeintellect.ai/dashboard/training/aarcssz9xy1iknd5h1pnxz1v
- Ready checkpoint: `wtz2ot0k6x4de7r49blsjre2` at step 5.
- Step-10 checkpoint record `hr9179ncyudvx3p07n64msea` remained `UPLOADING`.
- Step-null final adapter `x9lvrkyyqlo45e4mt5g6538p` was `READY` and deployed
  at `2026-06-16 19:46:45 UTC`.

## Trained Evals

| Eval | Model | Seed | Split | Difficulty | Reward | Label | Exact Tag | Raw JSON | Pred Book | Overconf Wrong | Output Tokens |
| --- | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trained-train-nearmiss-v010 | `Qwen/Qwen3.5-2B:x9lvrkyyqlo45e4mt5g6538p` | `20260616` | train | near_miss | `0.944` | `0.969` | `0.938` | `0.062` | `0.469` | `0.000` | `20.7` |
| trained-heldout-nearmiss-v010 | `Qwen/Qwen3.5-2B:x9lvrkyyqlo45e4mt5g6538p` | `424242` | heldout | near_miss | `0.911` | `0.938` | `0.969` | `0.031` | `0.469` | `0.062` | `20.7` |
| trained-heldout-balanced-v010 | `Qwen/Qwen3.5-2B:x9lvrkyyqlo45e4mt5g6538p` | `424242` | heldout | balanced | `0.981` | `1.000` | `1.000` | `0.000` | `0.438` | `0.000` | `20.6` |

Held-out near-miss reward improved from `0.599` to `0.911`, and held-out label
accuracy improved from `0.656` to `0.938`. The adapter also fixed the format
policy: exact result tags moved from `0.094` to `0.969`, and raw JSON dropped
from `0.906` to `0.031`. The balanced held-out regression check improved from
reward `0.829` and label `0.906` to reward `0.981` and label `1.000`.

## v0.2 Counterfeit Difficulty

The v0.1 `near_miss` task was solved too well, so v0.2.0 adds a
`counterfeit` difficulty. Counterfeit negatives are local, deterministic
near-copies of real Alice sentences: small substitutions, clause endings, or
prefix/suffix splices that are filtered against the source text so they are not
exact book sentences. Example negatives from a local sample:

- `Alice was beginning to get very tired of sitting near her cousin on the bank, and of having nothing to do.`
- `Presently she began again. I wonder if I shall fall straight through the earth!`
- `But do cats eat moths, I wonder? And here Alice began to get rather sleepy.`

Base evals on the harder version:

| Eval | Model | Seed | Split | Reward | Label | Exact Tag | Raw JSON | Pred Book | Pred Imitation | Overconf Wrong |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| base-train-counterfeit-v020 | `Qwen/Qwen3.5-2B` | `20260616` | train | `0.487` | `0.531` | `0.125` | `0.875` | `0.781` | `0.219` | `0.438` |
| base-heldout-counterfeit-v020 | `Qwen/Qwen3.5-2B` | `424242` | heldout | `0.459` | `0.500` | `0.125` | `0.844` | `0.844` | `0.125` | `0.469` |

The harder task moved the base model close to chance and exposed a strong
`book` bias. That made it a better target for a second 10-step run.

Config:

```text
episodes/2026-06-16-meta-writing-style-detector-001/configs/qwen2b_10step_v020_counterfeit_b32r2.toml
```

| Run | Model | Steps | Batch / Rollouts | Max Tokens | Status | Cost | Adapter | Reward Read |
| --- | --- | ---: | --- | ---: | --- | ---: | --- | --- |
| `omxc4vyg2m4sueunqm5lofjh` | `Qwen/Qwen3.5-2B` | 10 | 32 / 2 | 512 | completed | `$0.01` | `va6lbu0dbd1w1atnn83saeo2` | step 0 `0.573`, step 5 `0.316`, step 9 `0.483` |

Usage:

- Training: `52.83K` tokens, `$0.0081`.
- Inference input: `50.93K` tokens, `$0.0025`.
- Inference output: `8.18K` tokens, `$0.0012`.
- Total: `111.94K` tokens, about `$0.01`.

Training trace:

| Step | Reward | Label | Exact Tag | Schema | Raw JSON | Pred Book | Pred Imitation | Overconf Wrong | Tokens |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | `0.573` | `0.625` | `0.125` | `1.000` | `0.875` | `0.625` | `0.375` | `0.344` | `5.2K` |
| 1 | `0.476` | `0.500` | `0.094` | `1.000` | `0.906` | `0.750` | `0.250` | `0.375` | `5.1K` |
| 2 | `0.448` | `0.469` | `0.219` | `0.969` | `0.781` | `0.781` | `0.188` | `0.500` | `5.1K` |
| 3 | `0.485` | `0.531` | `0.062` | `0.906` | `0.844` | `0.219` | `0.688` | `0.375` | `5.2K` |
| 4 | `0.320` | `0.344` | `0.000` | `0.844` | `0.844` | `0.000` | `0.844` | `0.469` | `5.1K` |
| 5 | `0.316` | `0.344` | `0.000` | `0.812` | `0.812` | `0.031` | `0.781` | `0.469` | `5.1K` |
| 6 | `0.372` | `0.406` | `0.000` | `0.844` | `0.875` | `0.000` | `0.844` | `0.469` | `6.3K` |
| 7 | `0.380` | `0.406` | `0.000` | `1.000` | `1.000` | `0.031` | `0.969` | `0.562` | `5.3K` |
| 8 | `0.374` | `0.406` | `0.000` | `1.000` | `1.000` | `0.031` | `0.969` | `0.594` | `5.2K` |
| 9 | `0.483` | `0.531` | `0.000` | `1.000` | `1.000` | `0.031` | `0.969` | `0.469` | `5.2K` |

The second run did not solve the harder task. Instead, RL moved from the base
model's `book` bias into an all-imitation raw-JSON policy. The final adapter was
ready and deployed, but the step-specific checkpoint stayed `UPLOADING`.

Trained evals:

| Eval | Model | Seed | Split | Reward | Label | Exact Tag | Raw JSON | Pred Book | Pred Imitation | Book Correct | Imitation Correct |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trained-train-counterfeit-v020 | `Qwen/Qwen3.5-2B:va6lbu0dbd1w1atnn83saeo2` | `20260616` | train | `0.510` | `0.562` | `0.000` | `1.000` | `0.000` | `1.000` | `0.000` | `0.562` |
| trained-heldout-counterfeit-v020 | `Qwen/Qwen3.5-2B:va6lbu0dbd1w1atnn83saeo2` | `424242` | heldout | `0.511` | `0.562` | `0.000` | `1.000` | `0.000` | `1.000` | `0.000` | `0.562` |

The apparent reward improvement over the held-out base eval is not a real task
solution. The 32-example held-out sample has more imitations than book
sentences, and the trained policy predicts imitation for every example. This is
a clean class-prior shortcut, useful for the meta-learning corpus because the
auxiliary metrics reveal the failure while scalar reward alone is ambiguous.

## Observations

This is a useful first writing-style episode because the runs are cheap, the
base model is imperfect on harder settings, training dynamics are interpretable,
and held-out evals separate real transfer from shallow reward improvement. The
v0.1 near-miss run cleanly separates two learning channels: style/label
discrimination and output-contract learning. Both improve, but the format
improvement is the sharpest signal in the trace.

The final trained model became less overconfident. Mean confidence on held-out
near-miss fell from `0.867` to `0.709`, while overconfident wrong predictions
fell from `0.281` to `0.062`. That appears healthy here, though the model also
has many underconfident correct predictions; confidence calibration is worth
tracking in later style tasks.

The v0.2 counterfeit run shows the opposite lesson: making negatives more
realistic exposed a reward/dataset vulnerability. The model did not learn the
harder distinction; it learned a constant imitation policy that looked mildly
better on a small, imbalanced held-out sample. This argues for exactly balanced
training/eval batches or a pairwise variant where each prompt contains one real
sentence and one counterfeit sentence.

## Failure Modes To Watch

- The classifier may exploit superficial generated-template artifacts rather
  than style.
- Base models may know exact Alice sentences from pretraining, making `book`
  recognition easier than the intended style task.
- Binary label reward can improve through class-prior collapse; track
  `predicted_book`, `predicted_imitation`, `book_correct`, and
  `imitation_correct`.
- Confidence shaping may be gamed by outputting a constant moderate confidence.
- Prime Inference availability can block evals even after env push succeeds;
  verify `prime inference models --plain` before retrying evals.
- Step-specific checkpoint records can remain uploading while the step-null
  final adapter is ready and deployable.

## Next Steps

1. Treat v0.1.0/v0.2.0 as a complete first episode and commit the run/eval
   artifacts.
2. If continuing this environment, add an exactly balanced or pairwise
   counterfeit variant so class-prior collapse cannot score above chance.
3. After blocking the shortcut, rerun the same small Qwen 2B setup before
   model-size scaling.
4. Later, make the imitation source more realistic with LLM-generated near-miss
   sentences filtered against the source text, more books/authors, or
   author-pair labels.
