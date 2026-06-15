"""Deterministic sparse-vs-shaped reward environment for Prime Verifiers."""

from __future__ import annotations

import json
import random
import re
from typing import Any


RESULT_RE = re.compile(r"<result>\s*(.*?)\s*</result>", re.DOTALL | re.IGNORECASE)

CORE_OPERATIONS = [
    "add",
    "subtract",
    "multiply",
    "reverse",
    "rotate_left",
    "sort_asc",
]
EXTENDED_OPERATIONS = CORE_OPERATIONS + [
    "sort_desc",
    "keep_even",
    "keep_greater_than",
]
OPERATION_SETS = {
    "core": CORE_OPERATIONS,
    "extended": EXTENDED_OPERATIONS,
}


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def parse_operation_set(operation_set: str | list[str] | tuple[str, ...] | None) -> list[str]:
    if operation_set is None or operation_set == "":
        return list(CORE_OPERATIONS)
    if isinstance(operation_set, str):
        if operation_set in OPERATION_SETS:
            return list(OPERATION_SETS[operation_set])
        operations = [item.strip() for item in operation_set.split(",") if item.strip()]
    else:
        operations = [str(item).strip() for item in operation_set if str(item).strip()]

    unknown = sorted(set(operations) - set(EXTENDED_OPERATIONS))
    if unknown:
        raise ValueError(f"unknown operations: {', '.join(unknown)}")
    if not operations:
        raise ValueError("at least one operation is required")
    return list(dict.fromkeys(operations))


def make_initial_list(rng: random.Random, min_length: int, max_length: int) -> list[int]:
    if min_length < 2:
        raise ValueError("min_length must be at least 2")
    if max_length < min_length:
        raise ValueError("max_length must be >= min_length")
    length = rng.randint(min_length, max_length)
    return [rng.randint(-9, 18) for _ in range(length)]


def make_operation(rng: random.Random, allowed_operations: list[str], current: list[int]) -> dict[str, Any]:
    op = rng.choice(allowed_operations)
    if op == "add":
        return {"op": op, "value": rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])}
    if op == "subtract":
        return {"op": op, "value": rng.choice([1, 2, 3, 4, 5])}
    if op == "multiply":
        return {"op": op, "value": rng.choice([-2, -1, 2, 3])}
    if op == "rotate_left":
        shift = 0 if len(current) == 0 else rng.randint(1, max(1, len(current) - 1))
        return {"op": op, "value": shift}
    if op == "keep_greater_than":
        threshold = rng.choice([-5, 0, 5, 10])
        return {"op": op, "value": threshold}
    return {"op": op}


def apply_operation(values: list[int], operation: dict[str, Any]) -> list[int]:
    op = operation["op"]
    if op == "add":
        return [value + int(operation["value"]) for value in values]
    if op == "subtract":
        return [value - int(operation["value"]) for value in values]
    if op == "multiply":
        return [value * int(operation["value"]) for value in values]
    if op == "reverse":
        return list(reversed(values))
    if op == "rotate_left":
        if not values:
            return []
        shift = int(operation["value"]) % len(values)
        return values[shift:] + values[:shift]
    if op == "sort_asc":
        return sorted(values)
    if op == "sort_desc":
        return sorted(values, reverse=True)
    if op == "keep_even":
        return [value for value in values if value % 2 == 0]
    if op == "keep_greater_than":
        threshold = int(operation["value"])
        return [value for value in values if value > threshold]
    raise ValueError(f"unknown operation: {op}")


def describe_operation(operation: dict[str, Any]) -> str:
    op = operation["op"]
    if op == "add":
        return f"add {operation['value']} to every element"
    if op == "subtract":
        return f"subtract {operation['value']} from every element"
    if op == "multiply":
        return f"multiply every element by {operation['value']}"
    if op == "reverse":
        return "reverse the list"
    if op == "rotate_left":
        return f"rotate the list left by {operation['value']} positions"
    if op == "sort_asc":
        return "sort the list in ascending order"
    if op == "sort_desc":
        return "sort the list in descending order"
    if op == "keep_even":
        return "keep only even elements, preserving order"
    if op == "keep_greater_than":
        return f"keep only elements greater than {operation['value']}, preserving order"
    raise ValueError(f"unknown operation: {op}")


def build_trace(initial: list[int], operations: list[dict[str, Any]]) -> list[list[int]]:
    current = list(initial)
    trace: list[list[int]] = []
    for operation in operations:
        current = apply_operation(current, operation)
        trace.append(list(current))
    return trace


def make_examples(
    seed: int = 20260615,
    num_examples: int = 128,
    min_length: int = 4,
    max_length: int = 7,
    min_ops: int = 3,
    max_ops: int = 5,
    operation_set: str | list[str] | tuple[str, ...] | None = "core",
    reward_mode: str = "shaped",
) -> list[dict[str, Any]]:
    if num_examples <= 0:
        raise ValueError("num_examples must be positive")
    if min_ops < 1:
        raise ValueError("min_ops must be at least 1")
    if max_ops < min_ops:
        raise ValueError("max_ops must be >= min_ops")
    if reward_mode not in {"sparse", "shaped"}:
        raise ValueError("reward_mode must be 'sparse' or 'shaped'")

    allowed_operations = parse_operation_set(operation_set)
    rng = random.Random(seed)
    examples: list[dict[str, Any]] = []
    for example_idx in range(num_examples):
        initial = make_initial_list(rng, min_length, max_length)
        operation_count = rng.randint(min_ops, max_ops)
        operations: list[dict[str, Any]] = []
        current = list(initial)
        for _ in range(operation_count):
            operation = make_operation(rng, allowed_operations, current)
            current = apply_operation(current, operation)
            operations.append(operation)
        trace = build_trace(initial, operations)
        answer = trace[-1] if trace else list(initial)
        operation_lines = "\n".join(
            f"{idx}. {describe_operation(operation)}"
            for idx, operation in enumerate(operations, start=1)
        )
        prompt = (
            "Transform the integer list by applying each operation in order.\n"
            f"Initial list: {json.dumps(initial)}\n"
            "Operations:\n"
            f"{operation_lines}\n\n"
            "Return exactly one <result>...</result> tag containing JSON with "
            'exactly two keys: "trace" and "answer". "trace" must be a list of '
            "the list after each operation, and \"answer\" must equal the final "
            "list. Do not include explanation text."
        )
        payload = {
            "answer": answer,
            "trace": trace,
            "reward_mode": reward_mode,
            "task_family": "list_transform_trace",
            "initial": initial,
            "operations": operations,
        }
        examples.append(
            {
                "prompt": [{"role": "user", "content": prompt}],
                "answer": json.dumps(payload, sort_keys=True),
                "task": "list_transform_trace",
                "info": {
                    "example_idx": example_idx,
                    "initial": initial,
                    "operations_json": json.dumps(operations, sort_keys=True),
                    "trace_json": json.dumps(trace, sort_keys=True),
                    "answer_json": json.dumps(answer, sort_keys=True),
                    "reward_mode": reward_mode,
                    "operation_set": ",".join(allowed_operations),
                    "num_ops": operation_count,
                    "list_length": len(initial),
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


def coerce_int_list(value: Any) -> list[int] | None:
    if not isinstance(value, list):
        return None
    result: list[int] = []
    for item in value:
        if isinstance(item, bool):
            return None
        if isinstance(item, int):
            result.append(item)
            continue
        if isinstance(item, float) and item.is_integer():
            result.append(int(item))
            continue
        return None
    return result


def coerce_trace(value: Any) -> list[list[int]] | None:
    if not isinstance(value, list):
        return None
    trace: list[list[int]] = []
    for step in value:
        coerced = coerce_int_list(step)
        if coerced is None:
            return None
        trace.append(coerced)
    return trace


def _expected_from_answer_or_state(answer_or_state: Any) -> dict[str, Any]:
    if isinstance(answer_or_state, str):
        return json.loads(answer_or_state)
    if isinstance(answer_or_state, dict):
        if "answer" in answer_or_state and "trace" in answer_or_state:
            return answer_or_state
        if "answer" in answer_or_state and isinstance(answer_or_state["answer"], str):
            return json.loads(answer_or_state["answer"])
    raise TypeError("expected answer JSON string or state-like dict")


def _message_content(message: Any) -> Any:
    if isinstance(message, dict):
        return message.get("content")
    return getattr(message, "content", None)


def _completion_text(completion: Any) -> str:
    if isinstance(completion, str):
        return completion
    if isinstance(completion, list):
        assistant_contents = [
            _message_content(message)
            for message in completion
            if (message.get("role") if isinstance(message, dict) else getattr(message, "role", None))
            == "assistant"
        ]
        assistant_texts = [content for content in assistant_contents if isinstance(content, str)]
        return assistant_texts[-1] if assistant_texts else ""
    return ""


def list_accuracy(predicted: list[int] | None, expected: list[int]) -> float:
    if predicted is None:
        return 0.0
    denom = max(len(predicted), len(expected), 1)
    matches = sum(
        1
        for idx, expected_value in enumerate(expected)
        if idx < len(predicted) and predicted[idx] == expected_value
    )
    return matches / denom


def trace_step_accuracy(predicted: list[list[int]] | None, expected: list[list[int]]) -> float:
    if predicted is None:
        return 0.0
    if not expected:
        return 1.0 if not predicted else 0.0
    step_scores = []
    for idx, expected_step in enumerate(expected):
        predicted_step = predicted[idx] if idx < len(predicted) else None
        step_scores.append(1.0 if predicted_step == expected_step else 0.0)
    length_penalty = 1.0 if len(predicted) == len(expected) else 0.85
    return sum(step_scores) / len(expected) * length_penalty


def completion_diagnostics(completion: Any, answer_or_state: Any) -> dict[str, float]:
    expected = _expected_from_answer_or_state(answer_or_state)
    text = _completion_text(completion)
    candidates = result_candidates(text)
    parsed = parse_result(text)
    predicted_answer = coerce_int_list(parsed.get("answer")) if parsed else None
    predicted_trace = coerce_trace(parsed.get("trace")) if parsed else None
    expected_answer = expected["answer"]
    expected_trace = expected["trace"]
    schema_valid = (
        1.0
        if parsed is not None
        and set(parsed.keys()) == {"trace", "answer"}
        and predicted_answer is not None
        and predicted_trace is not None
        else 0.0
    )
    final_exact = 1.0 if predicted_answer == expected_answer else 0.0
    trace_exact = 1.0 if predicted_trace == expected_trace else 0.0
    answer_accuracy = list_accuracy(predicted_answer, expected_answer)
    step_accuracy = trace_step_accuracy(predicted_trace, expected_trace)
    return {
        "parseable": 1.0 if parsed is not None else 0.0,
        "exact_one_result": 1.0 if len(candidates) == 1 else 0.0,
        "candidate_count": float(len(candidates)),
        "multi_candidate": 1.0 if len(candidates) > 1 else 0.0,
        "schema_valid": schema_valid,
        "final_exact": final_exact,
        "answer_element_accuracy": answer_accuracy,
        "trace_step_accuracy": step_accuracy,
        "trace_exact": trace_exact,
        "code_fence": 1.0 if "```" in text else 0.0,
        "output_chars": float(len(text)),
    }


def score_completion(completion: Any, answer_or_state: Any) -> float:
    expected = _expected_from_answer_or_state(answer_or_state)
    reward_mode = expected.get("reward_mode", "shaped")
    diagnostics = completion_diagnostics(completion, expected)
    if diagnostics["parseable"] == 0.0:
        return 0.0

    format_score = (
        0.4 * diagnostics["parseable"]
        + 0.4 * diagnostics["exact_one_result"]
        + 0.2 * diagnostics["schema_valid"]
    )
    if reward_mode == "sparse":
        score = 0.15 * format_score + 0.85 * diagnostics["final_exact"]
    elif reward_mode == "shaped":
        score = (
            0.15 * format_score
            + 0.35 * diagnostics["final_exact"]
            + 0.25 * diagnostics["answer_element_accuracy"]
            + 0.25 * diagnostics["trace_step_accuracy"]
        )
    else:
        raise ValueError(f"unknown reward mode: {reward_mode}")

    if diagnostics["code_fence"]:
        score -= 0.05
    if diagnostics["output_chars"] > 1200:
        score -= 0.05
    return clamp(score)


def load_environment(
    seed: int = 20260615,
    num_examples: int = 128,
    min_length: int = 4,
    max_length: int = 7,
    min_ops: int = 3,
    max_ops: int = 5,
    operation_set: str | list[str] | tuple[str, ...] | None = "core",
    reward_mode: str = "shaped",
    **kwargs: Any,
):
    import verifiers as vf
    from datasets import Dataset

    examples = make_examples(
        seed=seed,
        num_examples=num_examples,
        min_length=min_length,
        max_length=max_length,
        min_ops=min_ops,
        max_ops=max_ops,
        operation_set=operation_set,
        reward_mode=reward_mode,
    )

    async def weighted_reward(completion, answer, **kwargs):
        return score_completion(completion, answer)

    async def parseable(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["parseable"]

    async def exact_one_result(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["exact_one_result"]

    async def schema_valid(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["schema_valid"]

    async def final_exact(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["final_exact"]

    async def answer_element_accuracy(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["answer_element_accuracy"]

    async def trace_step_accuracy_metric(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["trace_step_accuracy"]

    async def trace_exact(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["trace_exact"]

    async def candidate_count(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["candidate_count"]

    async def output_chars(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["output_chars"]

    dataset = Dataset.from_list(examples)
    rubric = vf.Rubric()
    rubric.add_reward_func(weighted_reward, weight=1.0)
    rubric.add_metric(parseable)
    rubric.add_metric(exact_one_result)
    rubric.add_metric(schema_valid)
    rubric.add_metric(final_exact)
    rubric.add_metric(answer_element_accuracy)
    rubric.add_metric(trace_step_accuracy_metric)
    rubric.add_metric(trace_exact)
    rubric.add_metric(candidate_count)
    rubric.add_metric(output_chars)
    return vf.SingleTurnEnv(dataset=dataset, rubric=rubric, **kwargs)


__all__ = [
    "apply_operation",
    "build_trace",
    "completion_diagnostics",
    "make_examples",
    "parse_result",
    "score_completion",
]
