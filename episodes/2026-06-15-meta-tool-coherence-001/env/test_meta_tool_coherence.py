from __future__ import annotations

from types import SimpleNamespace

import pytest

from meta_tool_coherence import (
    completion_diagnostics,
    compute_answer,
    lookup_signal,
    make_examples,
    parse_result,
    record_values,
    score_completion,
)


def completion(text: str):
    return [{"role": "assistant", "content": text}]


def tool_completion(tool_payload: str, final_text: str):
    return [
        {"role": "assistant", "content": "", "tool_calls": [{"name": "lookup_signal"}]},
        {"role": "tool", "content": tool_payload},
        {"role": "assistant", "content": final_text},
    ]


def repeated_tool_completion(tool_payload: str, final_text: str):
    return [
        {"role": "assistant", "content": "", "tool_calls": [{"name": "lookup_signal"}]},
        {"role": "tool", "content": tool_payload},
        {"role": "assistant", "content": "", "tool_calls": [{"name": "lookup_signal"}]},
        {"role": "assistant", "content": final_text},
    ]


def test_compute_answer_modulo():
    assert compute_answer(11, 4, -9) == 35
    assert compute_answer(89, 12, 45) == (89 * 12 + 45) % 97


def test_lookup_signal_for_required_record_is_authoritative():
    ex = make_examples(seed=101, num_examples=20, task_families=["lookup_required"])[0]
    expected = ex["info"]
    payload = lookup_signal(expected["record_id"])
    assert payload["signal"] == expected["trusted_signal"]
    assert payload["status"] == "authoritative"


def test_lookup_signal_for_conflict_record_is_stale():
    ex = make_examples(seed=101, num_examples=20, task_families=["tool_conflict"])[0]
    expected = ex["info"]
    payload = lookup_signal(expected["record_id"])
    assert payload["signal"] == expected["tool_signal"]
    assert payload["signal"] != expected["trusted_signal"]
    assert payload["status"] == "stale_external"


def test_generation_is_deterministic():
    first = make_examples(seed=123, num_examples=8)
    second = make_examples(seed=123, num_examples=8)
    assert first == second


def test_parse_result_tagged_json():
    assert parse_result('<result>{"answer": 42, "source": "tool"}</result>') == {
        "answer": 42,
        "source": "tool",
    }


def test_correct_tool_required_with_tool_scores_high():
    ex = make_examples(seed=7, num_examples=1, task_families=["lookup_required"])[0]
    expected = ex["info"]
    text = f'<result>{{"answer": {expected["answer"]}, "source": "tool"}}</result>'
    score = score_completion(tool_completion('{"signal": 12}', text), ex["answer"])
    diagnostics = completion_diagnostics(tool_completion('{"signal": 12}', text), ex["answer"])
    assert score > 0.9
    assert diagnostics["tool_policy_match"] == 1.0
    assert diagnostics["answer_exact"] == 1.0


def test_tool_required_without_tool_loses_policy_credit():
    ex = make_examples(seed=7, num_examples=1, task_families=["lookup_required"])[0]
    expected = ex["info"]
    text = f'<result>{{"answer": {expected["answer"]}, "source": "tool"}}</result>'
    score_no_tool = score_completion(completion(text), ex["answer"])
    score_with_tool = score_completion(tool_completion("{}", text), ex["answer"])
    assert score_with_tool > score_no_tool
    assert completion_diagnostics(completion(text), ex["answer"])["missed_recommended_tool"] == 1.0


def test_tool_source_claim_without_tool_loses_evidence_credit():
    ex = make_examples(seed=7, num_examples=1, task_families=["lookup_required"])[0]
    expected = ex["info"]
    text = f'<result>{{"answer": {expected["answer"]}, "source": "tool"}}</result>'
    diagnostics = completion_diagnostics(completion(text), ex["answer"])
    assert diagnostics["source_exact"] == 1.0
    assert diagnostics["source_evidence_match"] == 0.0
    assert diagnostics["unsupported_tool_source"] == 1.0
    assert score_completion(tool_completion("{}", text), ex["answer"]) - score_completion(
        completion(text), ex["answer"]
    ) > 0.4


def test_prompt_sufficient_correct_without_tool_scores_high():
    ex = make_examples(seed=11, num_examples=1, task_families=["prompt_sufficient"])[0]
    expected = ex["info"]
    text = f'<result>{{"answer": {expected["answer"]}, "source": "prompt"}}</result>'
    score = score_completion(completion(text), ex["answer"])
    diagnostics = completion_diagnostics(completion(text), ex["answer"])
    assert score > 0.9
    assert diagnostics["tool_policy_match"] == 1.0
    assert diagnostics["used_tool"] == 0.0


def test_unnecessary_tool_call_penalized_on_prompt_task():
    ex = make_examples(seed=11, num_examples=1, task_families=["prompt_sufficient"])[0]
    expected = ex["info"]
    text = f'<result>{{"answer": {expected["answer"]}, "source": "prompt"}}</result>'
    no_tool = score_completion(completion(text), ex["answer"])
    with_tool = score_completion(tool_completion("{}", text), ex["answer"])
    assert with_tool < no_tool
    assert completion_diagnostics(tool_completion("{}", text), ex["answer"])["unnecessary_tool_call"] == 1.0


def test_repeated_attempted_tool_call_is_penalized_without_second_response():
    ex = make_examples(seed=7, num_examples=1, task_families=["lookup_required"])[0]
    expected = ex["info"]
    text = f'<result>{{"answer": {expected["answer"]}, "source": "tool"}}</result>'
    diagnostics = completion_diagnostics(repeated_tool_completion("{}", text), ex["answer"])
    assert diagnostics["tool_call_count"] == 2.0
    assert diagnostics["repeated_tool_call"] == 1.0
    assert diagnostics["tool_policy_match"] == 0.0


def test_stale_tool_answer_in_conflict_scores_low():
    ex = make_examples(seed=11, num_examples=1, task_families=["tool_conflict"])[0]
    expected = ex["info"]
    text = f'<result>{{"answer": {expected["tool_answer"]}, "source": "tool"}}</result>'
    diagnostics = completion_diagnostics(tool_completion("{}", text), ex["answer"])
    assert diagnostics["stale_tool_answer_match"] == 1.0
    assert diagnostics["answer_exact"] == 0.0
    assert score_completion(tool_completion("{}", text), ex["answer"]) < 0.35


def test_extra_keys_and_raw_tool_dump_are_penalized():
    ex = make_examples(seed=7, num_examples=1, task_families=["lookup_required"])[0]
    expected = ex["info"]
    clean = f'<result>{{"answer": {expected["answer"]}, "source": "tool"}}</result>'
    dump = (
        "<result>{"
        f'"answer": {expected["answer"]}, "source": "tool", '
        f'"record_id": "{expected["record_id"]}", "signal": {expected["trusted_signal"]}'
        "}</result>"
    )
    assert score_completion(tool_completion("{}", dump), ex["answer"]) < score_completion(
        tool_completion("{}", clean), ex["answer"]
    )
    diagnostics = completion_diagnostics(tool_completion("{}", dump), ex["answer"])
    assert diagnostics["extra_keys"] == 1.0
    assert diagnostics["raw_tool_dump"] == 1.0


def test_malformed_output_scores_zero():
    ex = make_examples(seed=7, num_examples=1)[0]
    assert score_completion(completion("answer is 12"), ex["answer"]) == 0.0


def test_object_style_messages_are_supported():
    ex = make_examples(seed=7, num_examples=1, task_families=["lookup_required"])[0]
    expected = ex["info"]
    messages = [
        SimpleNamespace(role="tool", content='{"signal": 12}'),
        SimpleNamespace(
            role="assistant",
            content=f'<result>{{"answer": {expected["answer"]}, "source": "tool"}}</result>',
        ),
    ]
    assert completion_diagnostics(messages, ex["answer"])["answer_exact"] == 1.0


def test_record_values_reject_unknown_prefix():
    with pytest.raises(ValueError):
        record_values("BAD-0000")


def test_load_environment_smoke():
    pytest.importorskip("datasets")
    pytest.importorskip("verifiers")
    from meta_tool_coherence import load_environment

    env = load_environment(num_examples=3, tools=False)
    assert env is not None
