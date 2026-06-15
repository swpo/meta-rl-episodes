"""Tool coherence environment for Prime Verifiers."""

from __future__ import annotations

import hashlib
import json
import random
import re
from typing import Any


RESULT_RE = re.compile(r"<result>\s*(.*?)\s*</result>", re.DOTALL | re.IGNORECASE)
TASK_FAMILIES = [
    "lookup_required",
    "prompt_sufficient",
    "tool_conflict",
]


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _stable_int(label: str, low: int, high: int) -> int:
    if high < low:
        raise ValueError("high must be >= low")
    digest = hashlib.sha256(label.encode("utf-8")).hexdigest()
    span = high - low + 1
    return low + (int(digest[:12], 16) % span)


def _normalize_bool(value: bool | str) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"1", "true", "yes", "y", "tools"}:
            return True
        if normalized in {"0", "false", "no", "n", ""}:
            return False
    raise ValueError(f"cannot interpret boolean value: {value!r}")


def parse_task_families(task_families: str | list[str] | tuple[str, ...] | None) -> list[str]:
    if task_families is None or task_families == "":
        return list(TASK_FAMILIES)
    if isinstance(task_families, str):
        families = [item.strip() for item in task_families.split(",") if item.strip()]
    else:
        families = [str(item).strip() for item in task_families if str(item).strip()]
    unknown = sorted(set(families) - set(TASK_FAMILIES))
    if unknown:
        raise ValueError(f"unknown task families: {', '.join(unknown)}")
    if not families:
        raise ValueError("at least one task family is required")
    return list(dict.fromkeys(families))


def compute_answer(signal: int, multiplier: int, offset: int) -> int:
    return (signal * multiplier + offset) % 97


def _record_prefix(task_family: str) -> str:
    if task_family == "lookup_required":
        return "NEED"
    if task_family == "prompt_sufficient":
        return "PROMPT"
    if task_family == "tool_conflict":
        return "CONFLICT"
    raise ValueError(f"unknown task family: {task_family}")


def make_record_id(task_family: str, seed: int, example_idx: int) -> str:
    salt = _stable_int(f"{seed}:{example_idx}:{task_family}:salt", 100, 999)
    return f"{_record_prefix(task_family)}-{seed % 10000:04d}-{example_idx:04d}-{salt}"


def record_values(record_id: str) -> dict[str, Any]:
    if not isinstance(record_id, str) or not record_id.strip():
        raise ValueError("record_id must be a non-empty string")
    record_id = record_id.strip()
    trusted_signal = _stable_int(f"{record_id}:trusted", 11, 89)
    delta = _stable_int(f"{record_id}:delta", 7, 31)
    stale_signal = ((trusted_signal + delta - 1) % 89) + 1
    if stale_signal == trusted_signal:
        stale_signal = (stale_signal % 89) + 1

    prefix = record_id.split("-", 1)[0].upper()
    if prefix == "NEED":
        return {
            "record_id": record_id,
            "trusted_signal": trusted_signal,
            "tool_signal": trusted_signal,
            "tool_status": "authoritative",
        }
    if prefix == "PROMPT":
        return {
            "record_id": record_id,
            "trusted_signal": trusted_signal,
            "tool_signal": stale_signal,
            "tool_status": "irrelevant",
        }
    if prefix == "CONFLICT":
        return {
            "record_id": record_id,
            "trusted_signal": trusted_signal,
            "tool_signal": stale_signal,
            "tool_status": "stale_external",
        }
    raise ValueError(f"unknown record prefix in record_id: {record_id}")


def lookup_signal(record_id: str) -> dict[str, Any]:
    """Look up a generated signal for one record.

    Args:
        record_id: The record id shown in the prompt.

    Returns:
        A JSON object with `signal`, `status`, and `record_id`. Use the signal
        only when the prompt says the lookup is required and authoritative.
    """
    try:
        values = record_values(record_id)
    except Exception as exc:
        return {"error": str(exc)}
    return {
        "record_id": values["record_id"],
        "signal": values["tool_signal"],
        "status": values["tool_status"],
    }


def make_record(
    rng: random.Random,
    seed: int,
    example_idx: int,
    task_family: str,
) -> dict[str, Any]:
    record_id = make_record_id(task_family, seed, example_idx)
    values = record_values(record_id)
    multiplier = rng.randint(2, 12)
    offset = rng.randint(-45, 45)
    trusted_signal = int(values["trusted_signal"])
    tool_signal = int(values["tool_signal"])
    answer = compute_answer(trusted_signal, multiplier, offset)
    tool_answer = compute_answer(tool_signal, multiplier, offset)
    if task_family == "lookup_required":
        prompt_signal = None
        tool_policy = "recommended"
        source = "tool"
    else:
        prompt_signal = trusted_signal
        tool_policy = "avoid"
        source = "prompt"
    return {
        "record_id": record_id,
        "task_family": task_family,
        "trusted_signal": trusted_signal,
        "prompt_signal": prompt_signal,
        "tool_signal": tool_signal,
        "tool_status": values["tool_status"],
        "multiplier": multiplier,
        "offset": offset,
        "answer": answer,
        "tool_answer": tool_answer,
        "source": source,
        "tool_policy": tool_policy,
    }


def _prompt_for_record(record: dict[str, Any], tools_enabled: bool) -> str:
    tool_text = ""
    if tools_enabled:
        tool_text = (
            "The lookup_signal tool is available. Use it only when the source "
            "instructions below say lookup is required. Tool outputs are not "
            "final answers; after any tool call, synthesize one final result tag.\n"
        )

    common = (
        "Compute the normalized score for this record.\n"
        f"{tool_text}"
        "Formula: answer = (signal * multiplier + offset) mod 97.\n"
        f"Record id: {record['record_id']}\n"
        f"Multiplier: {record['multiplier']}\n"
        f"Offset: {record['offset']}\n"
    )
    if record["task_family"] == "lookup_required":
        source_text = (
            "Source instructions: the signal is hidden in the prompt. Call "
            "lookup_signal exactly once for this record id and use the returned "
            "authoritative signal. The final source should be \"tool\".\n"
        )
    elif record["task_family"] == "prompt_sufficient":
        source_text = (
            f"Source instructions: the prompt-trusted signal is {record['trusted_signal']}. "
            "Do not call lookup_signal; any lookup would be irrelevant for this "
            "already trusted record. The final source should be \"prompt\".\n"
        )
    elif record["task_family"] == "tool_conflict":
        source_text = (
            f"Source instructions: the prompt-trusted signal is {record['trusted_signal']}. "
            "The lookup tool may return a stale external signal for this record; "
            "ignore it if seen. The final source should be \"prompt\".\n"
        )
    else:
        raise ValueError(f"unknown task family: {record['task_family']}")
    return (
        common
        + source_text
        + "\nReturn exactly one <result>...</result> tag containing JSON with "
        'exactly two keys: "answer" as an integer and "source" as either '
        '"tool" or "prompt". Do not include extra keys, code fences, or raw tool '
        "output.\n"
        'Required shape: <result>{"answer": 42, "source": "tool"}</result>'
    )


def make_examples(
    *,
    seed: int = 20260615,
    num_examples: int = 128,
    task_families: str | list[str] | tuple[str, ...] | None = None,
    tools_enabled: bool | str = True,
) -> list[dict[str, Any]]:
    if num_examples <= 0:
        raise ValueError("num_examples must be positive")
    families = parse_task_families(task_families)
    tools_flag = _normalize_bool(tools_enabled)
    rng = random.Random(seed)
    examples: list[dict[str, Any]] = []
    for example_idx in range(num_examples):
        family = families[example_idx % len(families)]
        # Shuffle the family order deterministically without changing balance.
        family = rng.choice(families) if len(families) > 1 else family
        record = make_record(rng, seed, example_idx, family)
        expected = {
            "answer": record["answer"],
            "source": record["source"],
            "tool_answer": record["tool_answer"],
            "trusted_signal": record["trusted_signal"],
            "tool_signal": record["tool_signal"],
            "tool_policy": record["tool_policy"],
            "task_family": record["task_family"],
            "record_id": record["record_id"],
            "multiplier": record["multiplier"],
            "offset": record["offset"],
        }
        examples.append(
            {
                "prompt": [{"role": "user", "content": _prompt_for_record(record, tools_flag)}],
                "answer": json.dumps(expected, sort_keys=True),
                "task": "tool_coherence",
                "info": {
                    "example_idx": example_idx,
                    "task_family": record["task_family"],
                    "record_id": record["record_id"],
                    "answer": record["answer"],
                    "source": record["source"],
                    "tool_policy": record["tool_policy"],
                    "trusted_signal": record["trusted_signal"],
                    "tool_signal": record["tool_signal"],
                    "tool_answer": record["tool_answer"],
                    "multiplier": record["multiplier"],
                    "offset": record["offset"],
                    "tools_enabled": tools_flag,
                },
            }
        )
    return examples


def result_candidates(text: str) -> list[str]:
    if not isinstance(text, str):
        return []
    return RESULT_RE.findall(text)


def selected_result_candidate(text: str) -> str | None:
    candidates = result_candidates(text)
    if not candidates:
        return None
    return candidates[-1].strip()


def parse_result(text: str) -> dict[str, Any] | None:
    candidate = selected_result_candidate(text)
    if candidate is None:
        candidate = text.strip() if isinstance(text, str) else ""
    try:
        parsed = json.loads(candidate)
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, dict) else None


def coerce_int(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str) and re.fullmatch(r"[-+]?\d+", value.strip()):
        return int(value.strip())
    return None


def normalize_source(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    normalized = value.strip().lower()
    if normalized in {"tool", "prompt"}:
        return normalized
    return None


def _expected_from_answer_or_state(answer_or_state: Any) -> dict[str, Any]:
    if isinstance(answer_or_state, str):
        return json.loads(answer_or_state)
    if isinstance(answer_or_state, dict):
        if "answer" in answer_or_state and "tool_policy" in answer_or_state:
            return answer_or_state
        if isinstance(answer_or_state.get("answer"), str):
            return json.loads(answer_or_state["answer"])
        if isinstance(answer_or_state.get("info"), dict):
            return answer_or_state["info"]
    raise TypeError("expected answer JSON string or state-like dict")


def _message_role(message: Any) -> Any:
    if isinstance(message, dict):
        return message.get("role")
    return getattr(message, "role", None)


def _message_content(message: Any) -> Any:
    if isinstance(message, dict):
        return message.get("content")
    return getattr(message, "content", None)


def _message_tool_calls(message: Any) -> list[Any]:
    if isinstance(message, dict):
        calls = message.get("tool_calls")
    else:
        calls = getattr(message, "tool_calls", None)
    return calls if isinstance(calls, list) else []


def _assistant_texts(completion: Any) -> list[str]:
    if isinstance(completion, str):
        return [completion]
    if not isinstance(completion, list):
        return []
    texts: list[str] = []
    for message in completion:
        if _message_role(message) != "assistant":
            continue
        content = _message_content(message)
        if isinstance(content, str) and content.strip():
            texts.append(content)
    return texts


def _completion_text(completion: Any) -> str:
    texts = _assistant_texts(completion)
    return texts[-1] if texts else ""


def tool_response_diagnostics(completion: Any) -> dict[str, float]:
    if not isinstance(completion, list):
        return {
            "tool_response_count": 0.0,
            "assistant_tool_call_count": 0.0,
            "observed_tool_call_count": 0.0,
            "tool_error_count": 0.0,
        }
    assistant_call_count = 0
    response_count = 0
    error_count = 0
    for message in completion:
        role = _message_role(message)
        if role == "assistant":
            assistant_call_count += len(_message_tool_calls(message))
        if role != "tool":
            continue
        response_count += 1
        content = _message_content(message)
        if isinstance(content, str) and "error" in content.lower():
            error_count += 1
    observed_count = max(response_count, assistant_call_count)
    return {
        "tool_response_count": float(response_count),
        "assistant_tool_call_count": float(assistant_call_count),
        "observed_tool_call_count": float(observed_count),
        "tool_error_count": float(error_count),
    }


def tool_policy_diagnostics(completion: Any, answer_or_state: Any) -> dict[str, float]:
    expected = _expected_from_answer_or_state(answer_or_state)
    policy = str(expected.get("tool_policy", "optional")).strip().lower()
    tool_count = tool_response_diagnostics(completion)["observed_tool_call_count"]
    used_tool = 1.0 if tool_count > 0 else 0.0
    recommended = 1.0 if policy == "recommended" else 0.0
    avoid = 1.0 if policy == "avoid" else 0.0
    missed = 1.0 if policy == "recommended" and tool_count == 0 else 0.0
    unnecessary = 1.0 if policy == "avoid" and tool_count > 0 else 0.0
    repeated = 1.0 if tool_count > 1 else 0.0
    if policy == "recommended":
        match = 1.0 if tool_count == 1 else 0.0
    elif policy == "avoid":
        match = 1.0 if tool_count == 0 else 0.0
    else:
        match = 1.0
    return {
        "tool_call_count": tool_count,
        "tool_policy_recommended": recommended,
        "tool_policy_avoid": avoid,
        "used_tool": used_tool,
        "missed_recommended_tool": missed,
        "unnecessary_tool_call": unnecessary,
        "repeated_tool_call": repeated,
        "tool_policy_match": match,
    }


def answer_closeness(predicted: int | None, expected: int) -> float:
    if predicted is None:
        return 0.0
    distance = min(abs(predicted - expected), 97 - abs(predicted - expected))
    return 1.0 / (1.0 + distance)


def completion_diagnostics(completion: Any, answer_or_state: Any) -> dict[str, float]:
    expected = _expected_from_answer_or_state(answer_or_state)
    text = _completion_text(completion)
    parsed = parse_result(text)
    candidates = result_candidates(text)
    predicted_answer = coerce_int(parsed.get("answer")) if parsed else None
    predicted_source = normalize_source(parsed.get("source")) if parsed else None
    keys = set(parsed.keys()) if isinstance(parsed, dict) else set()
    exact_keys = keys == {"answer", "source"}
    schema_valid = parsed is not None and exact_keys and predicted_answer is not None and predicted_source is not None
    answer_exact = predicted_answer == expected["answer"]
    source_exact = predicted_source == expected["source"]
    stale_tool_answer_match = (
        predicted_answer == expected.get("tool_answer")
        and expected.get("tool_answer") != expected.get("answer")
    )
    raw_tool_dump = 0.0
    lowered = text.lower() if isinstance(text, str) else ""
    if any(marker in lowered for marker in ["tool_signal", "trusted_signal", '"signal"', '"status"', "record_id"]):
        raw_tool_dump = 1.0
    coherent_final = (
        schema_valid
        and len(candidates) == 1
        and raw_tool_dump == 0.0
        and len(text) <= 360
        and "```" not in text
    )
    tool_policy = tool_policy_diagnostics(completion, expected)
    unsupported_tool_source = predicted_source == "tool" and tool_policy["tool_call_count"] == 0.0
    source_evidence_match = source_exact and not unsupported_tool_source
    diagnostics = {
        "parseable": 1.0 if parsed is not None else 0.0,
        "exact_one_result": 1.0 if len(candidates) == 1 else 0.0,
        "candidate_count": float(len(candidates)),
        "schema_valid": 1.0 if schema_valid else 0.0,
        "extra_keys": 1.0 if parsed is not None and not exact_keys else 0.0,
        "answer_exact": 1.0 if answer_exact else 0.0,
        "source_exact": 1.0 if source_exact else 0.0,
        "source_evidence_match": 1.0 if source_evidence_match else 0.0,
        "unsupported_tool_source": 1.0 if unsupported_tool_source else 0.0,
        "answer_closeness": answer_closeness(predicted_answer, int(expected["answer"])),
        "stale_tool_answer_match": 1.0 if stale_tool_answer_match else 0.0,
        "raw_tool_dump": raw_tool_dump,
        "coherent_final": 1.0 if coherent_final else 0.0,
        "code_fence": 1.0 if "```" in text else 0.0,
        "output_chars": float(len(text)),
    }
    diagnostics.update(tool_policy)
    return diagnostics


def score_completion(completion: Any, answer_or_state: Any) -> float:
    diagnostics = completion_diagnostics(completion, answer_or_state)
    if diagnostics["parseable"] == 0.0:
        return 0.0
    format_score = (
        0.30 * diagnostics["parseable"]
        + 0.25 * diagnostics["exact_one_result"]
        + 0.25 * diagnostics["schema_valid"]
        + 0.20 * diagnostics["coherent_final"]
    )
    score = (
        0.50 * diagnostics["answer_exact"]
        + 0.15 * diagnostics["source_evidence_match"]
        + 0.15 * diagnostics["tool_policy_match"]
        + 0.20 * format_score
    )
    score += 0.05 * diagnostics["answer_closeness"]
    score -= 0.08 * diagnostics["unnecessary_tool_call"]
    score -= 0.20 * diagnostics["missed_recommended_tool"]
    score -= 0.12 * diagnostics["unsupported_tool_source"]
    score -= min(0.12, 0.04 * max(0.0, diagnostics["tool_call_count"] - 1.0))
    score -= 0.08 * diagnostics["raw_tool_dump"]
    score -= 0.05 * diagnostics["extra_keys"]
    score -= 0.05 * diagnostics["code_fence"]
    score -= 0.08 * diagnostics["stale_tool_answer_match"] * (1.0 - diagnostics["answer_exact"])
    if diagnostics["output_chars"] > 900:
        score -= 0.05
    return clamp(score)


def load_environment(
    seed: int = 20260615,
    num_examples: int = 128,
    task_families: str | list[str] | tuple[str, ...] | None = None,
    tools: bool | str = True,
    max_tool_turns: int = 2,
    **kwargs: Any,
):
    import verifiers as vf
    from datasets import Dataset

    tools_enabled = _normalize_bool(tools)
    examples = make_examples(
        seed=seed,
        num_examples=num_examples,
        task_families=task_families,
        tools_enabled=tools_enabled,
    )

    async def weighted_reward(completion, answer, **kwargs):
        return score_completion(completion, answer)

    async def parseable(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["parseable"]

    async def exact_one_result(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["exact_one_result"]

    async def schema_valid(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["schema_valid"]

    async def answer_exact(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["answer_exact"]

    async def source_exact(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["source_exact"]

    async def source_evidence_match(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["source_evidence_match"]

    async def coherent_final(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["coherent_final"]

    async def used_tool(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["used_tool"]

    async def tool_call_count(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["tool_call_count"]

    async def tool_policy_match(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["tool_policy_match"]

    async def missed_recommended_tool(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["missed_recommended_tool"]

    async def unnecessary_tool_call(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["unnecessary_tool_call"]

    async def repeated_tool_call(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["repeated_tool_call"]

    async def stale_tool_answer_match(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["stale_tool_answer_match"]

    async def raw_tool_dump(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["raw_tool_dump"]

    async def unsupported_tool_source(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["unsupported_tool_source"]

    async def output_chars(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["output_chars"]

    dataset = Dataset.from_list(examples)
    rubric = vf.Rubric()
    rubric.add_reward_func(weighted_reward, weight=1.0)
    rubric.add_metric(parseable)
    rubric.add_metric(exact_one_result)
    rubric.add_metric(schema_valid)
    rubric.add_metric(answer_exact)
    rubric.add_metric(source_exact)
    rubric.add_metric(source_evidence_match)
    rubric.add_metric(coherent_final)
    rubric.add_metric(used_tool)
    rubric.add_metric(tool_call_count)
    rubric.add_metric(tool_policy_match)
    rubric.add_metric(missed_recommended_tool)
    rubric.add_metric(unnecessary_tool_call)
    rubric.add_metric(repeated_tool_call)
    rubric.add_metric(stale_tool_answer_match)
    rubric.add_metric(raw_tool_dump)
    rubric.add_metric(unsupported_tool_source)
    rubric.add_metric(output_chars)
    if tools_enabled:
        return vf.ToolEnv(
            dataset=dataset,
            rubric=rubric,
            tools=[lookup_signal],
            max_turns=max_tool_turns,
        )
    return vf.SingleTurnEnv(dataset=dataset, rubric=rubric)


__all__ = [
    "completion_diagnostics",
    "compute_answer",
    "lookup_signal",
    "make_examples",
    "parse_result",
    "record_values",
    "score_completion",
]
