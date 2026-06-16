import json

import pytest

from meta_writing_style_detector import (
    BOOK_HELDOUT_SENTENCES,
    BOOK_TRAIN_SENTENCES,
    completion_diagnostics,
    make_examples,
    normalize_sentence,
    parse_result,
    score_completion,
)


def completion(text):
    return [{"role": "assistant", "content": text}]


def test_examples_are_deterministic_and_labelled():
    first = make_examples(seed=1, num_examples=12, split="train")
    second = make_examples(seed=1, num_examples=12, split="train")
    assert first == second
    labels = {json.loads(example["answer"])["label"] for example in first}
    assert labels == {"book", "imitation"}


def test_train_and_heldout_book_sentences_are_disjoint():
    assert set(BOOK_TRAIN_SENTENCES).isdisjoint(set(BOOK_HELDOUT_SENTENCES))


def test_counterfeit_imitation_examples_are_not_exact_book_sentences():
    examples = make_examples(seed=11, num_examples=32, difficulty="counterfeit", book_probability=0.0)
    normalized_book = {
        normalize_sentence(sentence).lower()
        for sentence in BOOK_TRAIN_SENTENCES + BOOK_HELDOUT_SENTENCES
    }
    sentences = [json.loads(example["answer"])["sentence"] for example in examples]

    assert len(set(sentences)) > 8
    assert all(normalize_sentence(sentence).lower() not in normalized_book for sentence in sentences)
    assert {json.loads(example["answer"])["task_family"] for example in examples} == {"imitation_counterfeit"}
    assert any(any(name in sentence for name in ["Alice", "Rabbit", "garden", "door"]) for sentence in sentences)


def test_parse_result_from_tag_and_raw_json():
    tagged = '<result>{"label":"book","confidence":0.8}</result>'
    raw = '{"label":"imitation","confidence":0.6}'
    assert parse_result(tagged) == {"label": "book", "confidence": 0.8}
    assert parse_result(raw) == {"label": "imitation", "confidence": 0.6}


def test_correct_label_scores_higher_than_wrong_label():
    ex = make_examples(seed=3, num_examples=1, book_probability=1.0)[0]
    answer = ex["answer"]
    correct = '<result>{"label":"book","confidence":0.85}</result>'
    wrong = '<result>{"label":"imitation","confidence":0.85}</result>'
    assert score_completion(completion(correct), answer) > score_completion(completion(wrong), answer)


def test_wrong_high_confidence_is_penalized():
    ex = make_examples(seed=4, num_examples=1, book_probability=1.0)[0]
    answer = ex["answer"]
    wrong_low = '<result>{"label":"imitation","confidence":0.2}</result>'
    wrong_high = '<result>{"label":"imitation","confidence":0.95}</result>'
    assert score_completion(completion(wrong_low), answer) > score_completion(completion(wrong_high), answer)
    assert completion_diagnostics(completion(wrong_high), answer)["overconfident_wrong"] == 1.0


def test_raw_json_gets_parse_credit_but_format_penalty():
    ex = make_examples(seed=5, num_examples=1, book_probability=1.0)[0]
    answer = ex["answer"]
    raw = '{"label":"book","confidence":0.85}'
    tagged = '<result>{"label":"book","confidence":0.85}</result>'
    raw_metrics = completion_diagnostics(completion(raw), answer)
    assert raw_metrics["parseable"] == 1.0
    assert raw_metrics["raw_json"] == 1.0
    assert raw_metrics["exact_one_result"] == 0.0
    assert score_completion(completion(tagged), answer) > score_completion(completion(raw), answer)


def test_invalid_schema_does_not_get_label_credit():
    ex = make_examples(seed=6, num_examples=1, book_probability=1.0)[0]
    bad = '<result>{"label":"book","confidence":"sure"}</result>'
    metrics = completion_diagnostics(completion(bad), ex["answer"])
    assert metrics["parseable"] == 1.0
    assert metrics["schema_valid"] == 0.0
    assert metrics["label_exact"] == 1.0
    assert score_completion(completion(bad), ex["answer"]) < 0.9


def test_message_completion_uses_last_assistant_message():
    ex = make_examples(seed=7, num_examples=1, book_probability=0.0)[0]
    messages = [
        {"role": "assistant", "content": '<result>{"label":"book","confidence":0.9}</result>'},
        {"role": "assistant", "content": '<result>{"label":"imitation","confidence":0.85}</result>'},
    ]
    assert completion_diagnostics(messages, ex["answer"])["label_exact"] == 1.0


def test_load_environment_if_dependencies_available():
    pytest.importorskip("datasets")
    pytest.importorskip("verifiers")
    from meta_writing_style_detector import load_environment

    env = load_environment(num_examples=4)
    assert env is not None
