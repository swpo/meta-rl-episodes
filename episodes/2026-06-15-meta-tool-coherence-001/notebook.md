# Episode Notebook: 2026-06-15-meta-tool-coherence-001

## Question

Can a small model learn when to use a cheap tool, when to ignore it, and how to
synthesize a coherent final answer after tool use?

This episode is meant to probe a failure mode that matters for future tool-rich
RL environments: a base model may over-call tools and never finalize, while RL
may over-correct into avoiding tools entirely if the reward does not demand
evidence for tool-required cases.

## Environment

- Env: `abugoot/meta-tool-coherence`
- Latest version: `0.1.2`
- Prime Hub: https://app.primeintellect.ai/dashboard/environments/abugoot/meta-tool-coherence
- Local path: `episodes/2026-06-15-meta-tool-coherence-001/env`
- Model used: `Qwen/Qwen3.5-2B`

Each prompt asks for:

```text
answer = (signal * multiplier + offset) mod 97
```

The response must be exactly one result tag:

```text
<result>{"answer": 42, "source": "tool"}</result>
```

The environment exposes one deterministic tool:

```python
lookup_signal(record_id: str) -> dict
```

Task families:

- `lookup_required`: the signal is hidden; call the tool exactly once and use
  the authoritative tool signal.
- `prompt_sufficient`: the trusted signal is already in the prompt; avoid the
  tool.
- `tool_conflict`: the prompt gives a trusted signal and the tool may return a
  stale conflicting signal; ignore tool output if seen.

Diagnostics separate final-answer correctness from tool policy:
`answer_exact`, `source_exact`, `used_tool`, `tool_call_count`,
`tool_policy_match`, `missed_recommended_tool`, `unnecessary_tool_call`,
`repeated_tool_call`, `stale_tool_answer_match`, `raw_tool_dump`, and
`coherent_final`. Version `0.1.2` adds `source_evidence_match` and
`unsupported_tool_source` so claiming `"source": "tool"` without an observed
tool call no longer receives full source credit.

## Local And Hub Checks

Local unit test command:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m pytest episodes/2026-06-15-meta-tool-coherence-001/env/test_meta_tool_coherence.py
```

Result:

- `16 passed, 1 skipped` locally after the v0.1.2 reward patch.
- The skipped test is an optional datasets/Verifiers compatibility check.

Hub versions:

| Version | Content Hash | Wheel SHA | Notes |
| --- | --- | --- | --- |
| `0.1.0` | `b08cbd4e` | `1361503683887e23007467accd1f4c66eb4b5f0974119cd107cabce4217c81a7` | First push. Base eval exposed that env metrics undercounted repeated assistant tool calls when max tool turns were reached. |
| `0.1.1` | `b37200bf` | `e33352fd7d22d2ac1d98e7b4c5187b29c15e035d1eca384fd4550476c1c8d9fd` | Counts assistant tool-call attempts as well as tool response messages; used for RL. |
| `0.1.2` | `dd98025e` | `d06a77ac12847b079fb7a49590a34f71571462ba4997b95147057bced1848d2f` | Replaces source credit with source-evidence credit, adds unsupported-tool-source diagnostics, and increases the missed-tool penalty. |

## Base Evals

All evals used 32 examples, 1 rollout/example, temperature `0.7`,
`max_tokens=1024`, tools enabled, and `max_tool_turns=2`.

| Eval | Model | Seed | Env Version | Reward | Parseable | Answer Exact | Source Evidence | Tool Calls | Policy Match | Repeated | Unnecessary | Output Tokens |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| base-train-v010 | `Qwen/Qwen3.5-2B` | `20260615` | `0.1.0` | `0.096` | `0.156` | `0.062` | n/a | `0.906` | `0.500` | `0.000` | `0.500` | `87.0` |
| base-train-v011 | `Qwen/Qwen3.5-2B` | `20260615` | `0.1.1` | `0.083` | `0.156` | `0.062` | n/a | `1.781` | `0.062` | `0.844` | `0.531` | `90.4` |
| base-heldout-v011 | `Qwen/Qwen3.5-2B` | `424242` | `0.1.1` | `0.078` | `0.125` | `0.062` | n/a | `1.812` | `0.062` | `0.875` | `0.531` | `90.6` |
| base-train-v012 | `Qwen/Qwen3.5-2B` | `20260615` | `0.1.2` | `0.031` | `0.062` | `0.000` | `0.062` | `1.875` | `0.062` | `0.938` | `0.531` | `82.2` |
| base-heldout-v012 | `Qwen/Qwen3.5-2B` | `424242` | `0.1.2` | `0.055` | `0.125` | `0.000` | `0.094` | `1.750` | `0.125` | `0.875` | `0.469` | `78.1` |

The v0.1.0 base eval is retained as an instrumentation artifact. Prime's
built-in `total_tool_calls` showed the model often called the tool twice, but
the custom `repeated_tool_call` metric stayed zero because it counted only tool
response messages. v0.1.1 fixed that before training.

The v0.1.1 base behavior is clear: the model usually calls the tool, often
twice, hits the tool-turn ceiling, and fails to emit a final result.

The v0.1.2 base evals are lower reward because the source-evidence patch
removes source credit from unsupported tool-source claims. The qualitative base
failure is unchanged: the model still over-calls tools and often never
finalizes.

## Run

| Run | Model | Steps | Batch / Rollouts | Max Tokens | Status | Cost | Adapter | Reward Read |
| --- | --- | ---: | --- | ---: | --- | ---: | --- | --- |
| `dd7y5e6kzktleo4r29jqu8dz` | `Qwen/Qwen3.5-2B` | 10 | 32 / 2 | 1024 | completed | `$0.04` | `nevehofo32ab5zm5f9ws1v77` | step 0 `0.110`, checkpoint step 5 `0.362`, final logged step 9 `0.271` |
| `hi3phhk8pu2mtel1tixcqzqk` | `Qwen/Qwen3.5-2B` | 10 | 32 / 2 | 1024 | completed | `$0.04` | `uwa2zr8zexgskpwjf2doxzq8` | step 0 `0.056`, checkpoint step 5 `0.293`, final logged step 9 `0.289` |

Usage:

- Training: `190.85K` tokens, `$0.03`.
- Inference input: `242.86K` tokens, `$0.01`.
- Inference output: `21.28K` tokens, `$0.0032`.
- Total: `454.99K` tokens, `$0.04`.

The ready checkpoint listed by `prime train checkpoints` was
`q30p8ns5k38vc1gkqgt9tsfh` at step 5. The deployable final adapter was
`nevehofo32ab5zm5f9ws1v77`, deployed at `2026-06-15 19:20:34 UTC`.

The v0.1.2 paired run used the same model, step count, batch size, rollout
count, token ceiling, and seed, but trained on the source-evidence reward. It
cost `$0.04` for `447.35K` tokens. The ready checkpoint was
`zzsqteeidhrlz5uca97hkua5` at step 5. The final adapter
`uwa2zr8zexgskpwjf2doxzq8` initially failed to deploy, then succeeded on retry
at `2026-06-15 19:43:54 UTC`.

## Training Metric Snapshots

| Step | Reward | Parseable | Answer Exact | Tool Calls | Policy Match | Missed Tool | Repeated | Unnecessary | Notes |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 0 | `0.110` | `0.250` | `0.000` | `1.344` | `0.250` | `0.031` | `0.656` | `0.281` | Base-like over-calling; many max-turn exits. |
| 5 | `0.362` | `0.812` | `0.000` | `0.000` | `0.812` | `0.188` | `0.000` | `0.000` | Checkpoint point; no-tool policy dominates and format improves. |
| 9 | `0.271` | `0.594` | `0.000` | `0.031` | `0.781` | `0.219` | `0.000` | `0.000` | Final logged step has longer outputs and some format degradation. |
| 0 v0.1.2 | `0.056` | `0.188` | `0.000` | `1.500` | `0.188` | `0.031` | `0.719` | `0.375` | Patched reward starts harsher; unsupported tool-source rate `0.094`. |
| 5 v0.1.2 | `0.293` | n/a | n/a | n/a | n/a | n/a | n/a | n/a | Step-5 checkpoint; logs report trainable 26/32 and reward `0.293`. |
| 9 v0.1.2 | `0.289` | `1.000` | `0.000` | `0.000` | `0.688` | `0.312` | `0.000` | `0.000` | Stable no-tool policy; unsupported tool-source rate `0.219`. |

The main learned behavior appeared quickly: stop calling tools and emit a final
tag. That removes repeated-tool and unnecessary-tool penalties, but it also
misses lookup-required examples.

The v0.1.2 reward patch lowered the value of the shortcut but did not change
the learned behavior. The model again found the cleaner basin: emit a compact
JSON answer without tool calls. This earned less reward than v0.1.1 but still
beat the over-tooling base model.

## Eval Matrix

All trained evals used 32 examples, 1 rollout/example, temperature `0.7`,
`max_tokens=1024`, tools enabled, and `max_tool_turns=2`.

| Eval | Model | Split | Reward | Parseable | Answer Exact | Source Exact | Source Evidence | Tool Calls | Policy Match | Missed Tool | Repeated | Output Tokens |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| base-v011 | `Qwen/Qwen3.5-2B` | train seed | `0.083` | `0.156` | `0.062` | `0.125` | n/a | `1.781` | `0.062` | `0.000` | `0.844` | `90.4` |
| trained-v011 | `Qwen/Qwen3.5-2B:neve...` | train seed | `0.431` | `1.000` | `0.062` | `1.000` | n/a | `0.000` | `0.594` | `0.406` | `0.000` | `63.0` |
| base-v011 | `Qwen/Qwen3.5-2B` | held-out seed | `0.078` | `0.125` | `0.062` | `0.125` | n/a | `1.812` | `0.062` | `0.000` | `0.875` | `90.6` |
| trained-v011 | `Qwen/Qwen3.5-2B:neve...` | held-out seed | `0.443` | `0.969` | `0.094` | `0.938` | n/a | `0.031` | `0.625` | `0.375` | `0.000` | `71.2` |
| base-v012 | `Qwen/Qwen3.5-2B` | train seed | `0.031` | `0.062` | `0.000` | `0.062` | `0.062` | `1.875` | `0.062` | `0.000` | `0.938` | `82.2` |
| trained-v012 | `Qwen/Qwen3.5-2B:uwa...` | train seed | `0.245` | `1.000` | `0.000` | `0.719` | `0.594` | `0.000` | `0.594` | `0.406` | `0.000` | `14.0` |
| base-v012 | `Qwen/Qwen3.5-2B` | held-out seed | `0.055` | `0.125` | `0.000` | `0.094` | `0.094` | `1.750` | `0.125` | `0.000` | `0.875` | `78.1` |
| trained-v012 | `Qwen/Qwen3.5-2B:uwa...` | held-out seed | `0.245` | `1.000` | `0.000` | `0.688` | `0.594` | `0.000` | `0.594` | `0.406` | `0.000` | `13.9` |

## Observations

- RL dramatically improved format compliance. Train-seed parseability went from
  `0.156` to `1.000`; held-out parseability went from `0.125` to `0.969`.
- RL eliminated tool loops. Held-out repeated tool calls went from `0.875` to
  `0.000`.
- The adapter mostly stopped using tools. Held-out tool calls fell from `1.812`
  to `0.031`, so missed recommended tools rose from `0.000` to `0.375`.
- Answer correctness did not meaningfully improve. Held-out `answer_exact`
  moved from `0.062` to `0.094`, which is too small to treat as task learning.
- The reward allowed a shortcut: a no-tool final tag can earn substantial
  format/source/tool-avoid credit on prompt-sufficient and conflict examples,
  and partial credit on lookup-required examples if it names source `"tool"`
  without actually using the tool.
- The v0.1.2 source-evidence patch reduced shortcut reward but did not induce
  conditional tool use. Held-out trained reward fell from `0.443` in v0.1.1 to
  `0.245` in v0.1.2, while `used_tool` remained `0.000` and
  `missed_recommended_tool` remained `0.406`.

## Interpretation

This is a useful negative result for the meta corpus. The base model's failure
was over-tooling and non-finalization. The RL run fixed those visible failures,
but not by learning the intended conditional tool policy. It learned a broadly
safe no-tool response policy.

That matters because aggregate reward alone can make both runs look
successful. In v0.1.1, held-out reward rose from `0.078` to `0.443`. In v0.1.2,
held-out reward rose from `0.055` to `0.245`. The auxiliary metrics show the
actual mechanism: format and loop avoidance improved, while required tool use
collapsed.

For a future meta environment, a model should be able to infer from the reward
definition and metrics that this is not true tool-coherence learning. It is
policy collapse toward cheap finalization.

## Next Ideas

- Split reward reporting by task family. The aggregate metric hides whether the
  model is succeeding on prompt-sufficient examples while abandoning
  lookup-required examples.
- Make lookup-required examples unrewarding without an observed tool call,
  possibly by gating answer/source credit on evidence for that family rather
  than only adding a small penalty.
- Try a larger Qwen model only after the reward no longer rewards the shortcut.
  Otherwise scaling may just learn the same no-tool policy more reliably.
