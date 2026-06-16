# Artifacts: 2026-06-16-meta-writing-style-detector-001

## Local Files

| Path | Kind | Notes |
| --- | --- | --- |
| `episodes/2026-06-16-meta-writing-style-detector-001/env/meta_writing_style_detector.py` | environment source | Deterministic book-vs-imitation generator, parser, reward, diagnostics, and Verifiers `load_environment`. |
| `episodes/2026-06-16-meta-writing-style-detector-001/env/test_meta_writing_style_detector.py` | tests | Determinism, split separation, parser behavior, confidence penalties, raw JSON penalty, message coercion, and optional Verifiers load. |
| `episodes/2026-06-16-meta-writing-style-detector-001/env/README.md` | env docs | Task overview, output contract, metrics, and source notes. |
| `episodes/2026-06-16-meta-writing-style-detector-001/env/pyproject.toml` | package metadata | Prime Hub package metadata, version `0.1.0`. |
| `episodes/2026-06-16-meta-writing-style-detector-001/configs/qwen2b_10step_v010_balanced_b32r2.toml` | training config | Planned first Qwen 2B 10-step hosted RL probe. |

## External Sources

| Label | URL | Notes |
| --- | --- | --- |
| Project Gutenberg Alice text | https://www.gutenberg.org/ebooks/11 | Public-domain source for book-derived sentences. |

## Prime Hosted Runs

None yet.

## Prime Environment

| Version | Created | Content Hash | Notes |
| --- | --- | --- | --- |
| `0.1.0` | 2026-06-16 15:02 UTC | `b2209327` | Wheel SHA `ccb5b45560a30f26f144daf2fc0fe7f183491623bdafbf5016ecabe0276a2399`. Environment id `bpc7vod0et2twmx7t39xyrnw`. |

## Local Evals

None yet. Base eval attempts were blocked by Prime Inference returning
`503 Authentication service temporarily unavailable` during model validation and
model listing.

## External Links

| Label | URL | Notes |
| --- | --- | --- |
| Prime environment | https://app.primeintellect.ai/dashboard/environments/abugoot/meta-writing-style-detector | `abugoot/meta-writing-style-detector@0.1.0` is latest. |
