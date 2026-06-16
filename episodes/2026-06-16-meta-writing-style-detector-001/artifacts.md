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

None yet. A `prime env push --visibility PUBLIC --plain` attempt built the
wheel successfully, then failed at upload with `API key unauthorized`.

## Local Evals

None yet.
