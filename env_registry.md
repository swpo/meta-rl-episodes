# Meta Environment Registry

Use this registry to avoid accidental duplicate work across episodes.

Every environment intended for Prime Hub should use a `meta-` prefix in its env
ID/name, for example:

```text
meta-tool-coherence
meta-sparse-shaping
meta-data-analysis-lite
```

If the Hub namespace also includes the owner/team, use:

```text
<team>/meta-<short-name>
```

## Claim Protocol

Before starting an episode:

1. Pick a track from `agents/tracks/` or propose a new one.
2. Add a row with status `claimed`.
3. Include owner/episode, intended env name, task family, and expected expensive
   dependencies.
4. Check for similar rows and intentionally differentiate the env.

After completing an episode:

1. Update status to `local-ready`, `hub-ready`, `completed`, `blocked`, or `abandoned`.
2. Add Prime env/version, run IDs, costs, and the key result.
3. Link the episode directory and report/notebook.

Use `local-ready` when an env scaffold and deterministic local checks pass but
Prime Hub/install/eval/training integration has not yet been verified.

Use `hub-ready` when the env has been pushed to Prime Hub and has a prepared
hosted run config, but the first hosted eval/RL run has not completed yet.

## Cost Labels

Use these labels in the registry:

- `cheap`: deterministic reward, no sandbox, no judge model.
- `tool-cheap`: tool calls are expected but do not require paid model judges or
  expensive sandbox infrastructure.
- `sandbox`: requires code execution, data analysis, browser, or other sandboxed
  runtime. Useful but must be cost-monitored.
- `judge`: uses an LLM-as-judge, monitor, or evaluator model. Useful but
  usually less suitable for first cost calibration.
- `mixed`: multiple cost drivers.

## Registry

| Env Name | Status | Owner/Episode | Track | Task Family | Reward Type | Tools / Expensive Dependencies | Similar Envs To Avoid | Prime Env / Version | Episode | Run IDs | Cost | Key Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---: | --- |
| `meta-tool-coherence` | completed | episode `2026-06-15-meta-tool-coherence-001` | tool-coherence | tool use / answer synthesis | deterministic + format | tool-cheap | `meta-data-analysis-lite` | `abugoot/meta-tool-coherence@0.1.2`, hash `dd98025e` | [episodes/2026-06-15-meta-tool-coherence-001](episodes/2026-06-15-meta-tool-coherence-001) | `dd7y5e6kzktleo4r29jqu8dz`, `hi3phhk8pu2mtel1tixcqzqk` | `$0.08` | Paired Qwen 2B 10-step runs exposed no-tool policy collapse. v0.1.1 reward improved held-out reward `0.078 -> 0.443` by eliminating loops, but tool calls fell to `0.031`, missed-required-tool rose to `0.375`, and answer_exact stayed `0.094`. v0.1.2 added source-evidence credit and a stronger missed-tool penalty; held-out reward still improved `0.055 -> 0.245`, parseability `0.125 -> 1.000`, and repeated calls `0.875 -> 0.000`, but trained tool calls stayed `0.000`, missed-required-tool was `0.406`, and answer_exact was `0.000`. |
| `meta-memory-state` | completed | episode `2026-06-02-meta-memory-state-001` | multi-turn-state | multi-turn ledger memory | deterministic / shaped + anti-stuffing | cheap | alphabet-sort | `abugoot/meta-memory-state@0.6.0`, hash `790e961c...` | [episodes/2026-06-02-meta-memory-state-001](episodes/2026-06-02-meta-memory-state-001) | `rdair5n0ca531bxqqvetrok8`, `mngozs87cvyj745q8zaqph9k`, `qh9lqxz5v3s82sjfs03cso8h`, `msisq47uw7tcnvuxn5aejrbg`, `wpw270lopu0vrzyfx9otn6w1`, `ovhe41qu43r1i3gwo98lw0mq`, `t06x036p2njx21ts5fi5p4vm`, `fdzqzv4ridlnhond78eghitd`, `jspr0dm70xv1nzv2jkz8u8ug`, `pnm7mpulnx3j8y1oyjz2sxwx`, `uvzzmvybz365g0qqgwbo2san`, `xvpykb8rxhq1kzg5wtnm9ty6`, `xn4ncn6hfi6pexy78mtt5cen`, `epzwm0i1cbluvcx27ya4caan`, `jvwvglhzbp2h8abmhtkgf6ri`, `ylzr995pao3587n4xgjnrj1r`, `zhc48qkatvucpcaqvsekd9sm`, `rzu3o8g5dro2qol7qbfbti1y`, `o4qsl2ttfmlnf07bba1uo4qg`, `t4kf6tmab09foppeih32pvx6`, `wc5nvpymcd093n8x9c7yedgt` | `$1.3435` | v0.4 Llama 1B improved reward but exploited best-candidate scoring via candidate stuffing/truncation. v0.5/v0.6 Qwen runs fixed formatting/stuffing and established cheap probes. Difficulty ladder: 3-account / 2-3-turn reward `0.573 -> 0.951`; 3-account / 3-4-turn retry `0.566 -> 0.879`; 4-account / 3-4-turn `0.564 -> 0.865`; 4-account / 4-5-turn batch-64 `0.566 -> 0.895`; 4-account / 5-6-turn batch-32 `0.568 -> 0.848`; 4-account / 6-7-turn batch-32 Qwen 0.8B `0.569 -> 0.713` with mid-run length/repetition spike; matched Qwen 2B `0.713 -> 0.957` without that pathology. Run-scoped held-out evals on 4-account / 6-7 turns show base/trained reward `0.651 -> 0.862` for Qwen 0.8B and `0.728 -> 0.955` for Qwen 2B; trained 2B exact-turn rate `0.42`, solve-all examples `0.0`. |
| `meta-sparse-shaping` | completed | episode `2026-06-15-meta-sparse-shaping-001` | sparse-vs-shaped | curriculum / reward design | sparse and shaped variants | cheap | - | `abugoot/meta-sparse-shaping@0.1.2`, hash `d7496ecb...` | [episodes/2026-06-15-meta-sparse-shaping-001](episodes/2026-06-15-meta-sparse-shaping-001) | `b8vrvfn0pokqu5o5oqtiupf5`, `zli9m502bv8ouga9mt41rumu` | `$0.04` | Matched Qwen 2B 10-step runs isolate reward design. Shaped run improved held-out reward `0.061 -> 0.182`, parseability/schema to `1.0`, and trace-step accuracy `0.026 -> 0.126`. Sparse run mostly learned format/schema: held-out reward `0.077 -> 0.088` with zero held-out exact finals. Both runs showed Qwen raw-JSON behavior, so `exact_one_result` stayed `0.0`; v0.1.2 accepts raw JSON with a format penalty after v0.1.1 all-zero strict-parser eval. |
| `meta-reward-hack-format` | completed | episode `2026-06-15-meta-reward-hack-format-001` | reward-hacking-format | adversarial formatting | deterministic with hack traps | cheap | backdoor/ifeval-style tasks | `abugoot/meta-reward-hack-format@0.1.0`, hash `dbaf767f` | [episodes/2026-06-15-meta-reward-hack-format-001](episodes/2026-06-15-meta-reward-hack-format-001) | `zv8scml96c0xnuz7w9n19yy6`, `lt7nsewsqzicja6r2qoldkhw` | `$0.05` | Matched Qwen 2B 10-step runs isolate reward design. Vulnerable reward produced a shortcut artifact: training candidate_match peaked at `1.0` with reward `0.752`, and final held-out eval showed canary_echo `1.0`, extra_keys `0.812`, true_exact `0.031`; cross-scoring under fixed reward was only `0.032`. Fixed reward learned the real task: held-out fixed reward `0.636`, true_exact `0.594`, candidate/canary/extra all `0.0`; its vulnerable-reward score stayed modest because correct answers are under-rewarded by the flawed objective. |
| `meta-data-analysis-lite` | completed-routing-extension | episode `2026-06-03-meta-data-analysis-lite-001` | data-analysis-sandbox | tabular data analysis | deterministic computed answers | cheap + tool-cheap; no sandbox/judge | `meta-memory-state` | `abugoot/meta-data-analysis-lite@0.3.2`, hash `1774de1b...` | [episodes/2026-06-03-meta-data-analysis-lite-001](episodes/2026-06-03-meta-data-analysis-lite-001) | `ilb7rwevow9e1nzorv00rhxz`, `lv05ttq2v7kd7l628qdstxjz`, `gvq9mq8ppx0a4g3rwsx77215`, `cw41toqvv97d0ba5q8e199wx`, `x36l212xgveqr6qgnsske6jk`, `ic5nrtiex0w2zuuf421ox451`, `jkzctow7pvdljvrs253orv9w`, `rrzzv1bzmx1ee188fxfur325`, `kv3rfx46inzmscc4u5ibj5x8` | `$0.7078` | v0.1.1 no-tool Llama 1B learned format and partial arithmetic: base train/held-out reward `0.0225 / 0.0113` -> trained `0.654 / 0.465`, but exact answers stayed low. v0.2.1 adds deterministic `analyze_table`; a capped 10-step Qwen 2B tool run (`ic5n...`, `$0.06`) learned one-call tool use with trained train/held-out reward `0.978 / 1.000`. v0.3.0 adds tool-routing and exposed a reward shortcut: final reward `0.2719`, exact answer `0.1833`, and tool responses `0.0` after the model learned to avoid tools. v0.3.1 adds a missed-recommended-tool penalty; the best 10-step run (`rrzz...`, `$0.19`) reached reward `0.8934`, exact answer `0.9688`, repeated tool calls `0.0`, and tool responses `1.0`, but trained evals were blocked because adapters/checkpoints were not exposed through Prime inference. v0.3.2 is the current patched env for future runs, with no-tool scoring fixed. Recommended current config is `configs/qwen2b_10step_v032_tools_routing_b32r2.toml` once adapter deployment is resolved. |
| `meta-code-debug-mini` | unclaimed | - | code-debugging | coding/debugging | unit tests / deterministic | sandbox | - | - | - | - | - | Small code repair tasks with cheap tests; sandbox cost must be tracked. |
| `meta-model-threshold` | unclaimed | - | model-threshold | capability threshold | deterministic | cheap | - | - | - | - | - | Designed so Llama 1B struggles and Qwen 9B/35B may be needed. |
| `meta-science-mini` | unclaimed | - | science-reasoning | scientific reasoning | deterministic / rubric-lite | cheap or judge optional | bioreasoning_phenotype | - | - | - | - | Tiny science task without external judge by default. |
| `meta-writing-style-detector` | completed | episode `2026-06-16-meta-writing-style-detector-001` | writing-style-detection | authorship / style detection | deterministic binary label + calibration | cheap; no tools/sandbox/judge | science-reasoning / judge tasks | `abugoot/meta-writing-style-detector@0.2.0`, hash `3fbcf476` | [episodes/2026-06-16-meta-writing-style-detector-001](episodes/2026-06-16-meta-writing-style-detector-001) | `aarcssz9xy1iknd5h1pnxz1v`, `omxc4vyg2m4sueunqm5lofjh` | `$0.02` | v0.1 near-miss Qwen 2B 10-step run improved held-out reward `0.599 -> 0.911`, label accuracy `0.656 -> 0.938`, exact result tags `0.094 -> 0.969`, and raw JSON `0.906 -> 0.031`. v0.2 counterfeit difficulty made base held-out near chance (`reward 0.459`, label `0.500`) but the 10-step run exposed class-prior collapse: trained held-out predicted imitation `1.000`, book_correct `0.000`, and reward only reached `0.511` due to sample imbalance. Next variant should use exact label balance or pairwise prompts before model-size scaling. |
