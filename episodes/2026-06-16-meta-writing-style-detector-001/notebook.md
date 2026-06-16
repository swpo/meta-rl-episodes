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
- Current local version: `0.1.0`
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
are deterministic local templates in three difficulties: `easy`, `balanced`,
and `near_miss`.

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

- `8 passed, 1 skipped`.
- The skipped test is the optional Verifiers/datasets load check when those
  dependencies are not available in the active test environment.

## Planned Eval Matrix

Use 32 examples, 1 rollout/example, temperature `0.7`, and `max_tokens=512`.

| Eval | Model | Split | Difficulty | Examples | Reward | Aux Metrics | Notes |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| base-train-v010 | `Qwen/Qwen3.5-2B` | train | balanced | 32 | pending | label_exact, book_correct, imitation_correct, overconfident_wrong | Before RL |
| base-heldout-v010 | `Qwen/Qwen3.5-2B` | heldout | balanced | 32 | pending | same | Disjoint book sentences |
| trained-train-v010 | adapter | train | balanced | 32 | pending | same | After RL if run is healthy |
| trained-heldout-v010 | adapter | heldout | balanced | 32 | pending | same | Main generalization check |

## Planned Hosted RL Smoke

Starter config:

```text
episodes/2026-06-16-meta-writing-style-detector-001/configs/qwen2b_10step_v010_balanced_b32r2.toml
```

The run is expected to be very cheap: no tools, no sandbox, no judge, compact
single-turn outputs, and `max_tokens=512`.

Prime push attempt:

- `prime env push --visibility PUBLIC --plain`
- Wheel build succeeded locally.
- Upload failed with `API key unauthorized`; `prime whoami --plain` failed with
  the same auth error.
- Headless login was started, but authentication did not complete during this
  turn. Hosted push/evals are blocked on refreshing Prime CLI auth.

## Observations

Pending local smoke and base eval.

## Failure Modes To Watch

- The classifier may exploit superficial generated-template artifacts rather
  than style.
- Base models may know exact Alice sentences from pretraining, making `book`
  recognition easier than the intended style task.
- Binary label reward can improve through class-prior collapse; track
  `predicted_book`, `book_correct`, and `imitation_correct`.
- Confidence shaping may be gamed by outputting a constant moderate confidence.
- Platform auth can block hosted env pushes; verify `prime whoami --plain`
  before starting the next hosted step.

## Next Steps

1. Refresh Prime CLI auth and confirm `prime whoami --plain`.
2. Push `abugoot/meta-writing-style-detector@0.1.0` to Prime if the smoke is
   healthy.
3. Run base train/held-out evals before launching the 10-step RL probe.
