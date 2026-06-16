"""Book-vs-imitation writing style detection environment."""

from __future__ import annotations

import json
import random
import re
from typing import Any


RESULT_RE = re.compile(r"<result>\s*(.*?)\s*</result>", re.DOTALL | re.IGNORECASE)
LABELS = {"book", "imitation"}

BOOK_TRAIN_SENTENCES = [
    "Alice was beginning to get very tired of sitting by her sister on the bank, and of having nothing to do.",
    "Once or twice she had peeped into the book her sister was reading, but it had no pictures or conversations in it.",
    "So she was considering in her own mind whether the pleasure of making a daisy-chain would be worth the trouble of getting up and picking the daisies.",
    "There was nothing so very remarkable in that; nor did Alice think it so very much out of the way to hear the Rabbit say to itself, \"Oh dear! Oh dear! I shall be late!\"",
    "In another moment down went Alice after it, never once considering how in the world she was to get out again.",
    "The rabbit-hole went straight on like a tunnel for some way, and then dipped suddenly down.",
    "Either the well was very deep, or she fell very slowly, for she had plenty of time as she went down to look about her.",
    "First, she tried to look down and make out what she was coming to, but it was too dark to see anything.",
    "She took down a jar from one of the shelves as she passed; it was labelled \"ORANGE MARMALADE\", but to her great disappointment it was empty.",
    "Down, down, down. Would the fall never come to an end?",
    "I wonder how many miles I have fallen by this time? she said aloud.",
    "Presently she began again. I wonder if I shall fall right through the earth!",
    "There was nothing else to do, so Alice soon began talking again.",
    "But do cats eat bats, I wonder? And here Alice began to get rather sleepy.",
    "Alice was not a bit hurt, and she jumped up on to her feet in a moment.",
    "There was not a moment to be lost: away went Alice like the wind.",
    "There were doors all round the hall, but they were all locked.",
    "Suddenly she came upon a little three-legged table, all made of solid glass.",
]

BOOK_HELDOUT_SENTENCES = [
    "How she longed to get out of that dark hall, and wander about among those beds of bright flowers and those cool fountains.",
    "There seemed to be no use in waiting by the little door, so she went back to the table.",
    "It was all very well to say \"Drink me,\" but the wise little Alice was not going to do that in a hurry.",
    "However, this bottle was not marked \"poison,\" so Alice ventured to taste it.",
    "\"What a curious feeling!\" said Alice; \"I must be shutting up like a telescope.\"",
    "After a while, finding that nothing more happened, she decided on going into the garden at once.",
    "Come, there is no use in crying like that! said Alice to herself, rather sharply.",
    "She generally gave herself very good advice, though she very seldom followed it.",
    "Soon her eye fell on a little glass box that was lying under the table.",
    "She ate a little bit, and said anxiously to herself, \"Which way? Which way?\"",
    "\"Curiouser and curiouser!\" cried Alice, for the moment quite forgetting how to speak good English.",
    "Oh, my poor little feet, I wonder who will put on your shoes and stockings for you now, dears?",
    "Poor Alice! It was as much as she could do, lying down on one side, to look through into the garden.",
    "After a time she heard a little pattering of feet in the distance, and she hastily dried her eyes to see what was coming.",
    "Dear, dear! How queer everything is to-day! And yesterday things went on just as usual.",
    "But if I am not the same, the next question is, Who in the world am I?",
    "London is the capital of Paris, and Paris is the capital of Rome, and Rome--no, that is all wrong, I am certain!",
    "Everything is so out-of-the-way down here, that I should think very likely it can talk.",
]

IMITATION_SUBJECTS = [
    "Alice",
    "the child",
    "the little traveller",
    "the curious girl",
    "the hurried Rabbit",
    "Dinah",
]

IMITATION_PLACES = [
    "the long hall",
    "the garden door",
    "the shadowed passage",
    "the bank beside her sister",
    "the little table",
    "the tunnel under the hedge",
]

IMITATION_EVENTS = [
    "paused to consider whether the situation had become stranger than she expected",
    "wondered if a sensible answer might appear if she waited politely",
    "felt that the day had arranged itself into a puzzle for her benefit",
    "noticed that every ordinary object seemed to be offering a new rule",
    "tried to decide whether curiosity was a safe guide or only a troublesome habit",
    "decided that being surprised was now almost the proper way to proceed",
]

MODERN_EXPLANATIONS = [
    "as though the scene wanted to teach her a lesson about uncertainty",
    "with the calm confusion of someone trying to interpret a dream",
    "while the room seemed to rearrange itself around her expectations",
    "as if the whole adventure had been designed to test her patience",
    "in a way that made the ordinary world feel suddenly negotiable",
]

COUNTERFEIT_PHRASE_REPLACEMENTS = [
    ("very tired", "rather weary"),
    ("sitting by her sister", "sitting near her cousin"),
    ("no pictures or conversations", "no riddles or conversations"),
    ("making a daisy-chain", "making a chain of daisies"),
    ("very much out of the way", "so very much out of the common way"),
    ("I shall be late", "I am quite late"),
    ("never once considering", "without once considering"),
    ("straight on like a tunnel", "straight ahead like a passage"),
    ("fell very slowly", "fell quite slowly"),
    ("too dark to see anything", "too dim to see anything"),
    ("ORANGE MARMALADE", "LEMON MARMALADE"),
    ("Would the fall never come to an end?", "Would the falling never come to an end?"),
    ("right through the earth", "straight through the earth"),
    ("There was nothing else to do", "There seemed nothing else to do"),
    ("cats eat bats", "cats eat moths"),
    ("not a bit hurt", "not in the least hurt"),
    ("like the wind", "like a gust of wind"),
    ("doors all round the hall", "doors around the hall"),
    ("solid glass", "clear glass"),
    ("beds of bright flowers", "beds of pale flowers"),
    ("cool fountains", "cold fountains"),
    ("no use in waiting", "not much use in waiting"),
    ("wise little Alice", "careful little Alice"),
    ("not marked \"poison\"", "not labelled \"poison\""),
    ("shutting up like a telescope", "folding up like a telescope"),
    ("the garden at once", "the garden directly"),
    ("rather sharply", "rather severely"),
    ("very good advice", "excellent advice"),
    ("little glass box", "tiny glass box"),
    ("Which way? Which way?", "Which way now? Which way?"),
    ("Curiouser and curiouser!", "Stranger and stranger!"),
    ("poor little feet", "poor small feet"),
    ("pattering of feet", "padding of feet"),
    ("How queer everything is to-day!", "How odd everything is to-day!"),
    ("Who in the world am I?", "Who in all the world am I?"),
    ("capital of Paris", "capital of Spain"),
    ("very likely it can talk", "quite likely it can answer"),
]

COUNTERFEIT_SINGLE_WORD_REPLACEMENTS = [
    ("very", "quite"),
    ("little", "small"),
    ("curious", "peculiar"),
    ("queer", "odd"),
    ("hastily", "quickly"),
    ("generally", "usually"),
    ("presently", "afterwards"),
    ("suddenly", "all at once"),
    ("wonder", "suppose"),
]

COUNTERFEIT_CLAUSE_ENDINGS = [
    "and she began to wonder what would happen next.",
    "but she could not quite make out what it meant.",
    "for everything seemed to be going the wrong way.",
    "and this made the whole matter more puzzling than before.",
    "though she was not at all sure that this was the right way to begin.",
    "while the little room seemed to have changed its mind about her.",
]


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def normalize_sentence(sentence: str) -> str:
    return " ".join(sentence.strip().split())


def split_sentences(split: str) -> list[str]:
    if split == "train":
        return BOOK_TRAIN_SENTENCES
    if split == "heldout":
        return BOOK_HELDOUT_SENTENCES
    if split == "all":
        return BOOK_TRAIN_SENTENCES + BOOK_HELDOUT_SENTENCES
    raise ValueError("split must be 'train', 'heldout', or 'all'")


def sentence_prefix(sentence: str) -> str:
    for separator in [",", ";", ":"]:
        if separator in sentence:
            prefix = sentence.split(separator, 1)[0].strip()
            if len(prefix.split()) >= 5:
                return prefix
    words = sentence.split()
    return " ".join(words[: min(12, max(6, len(words) // 2))])


def sentence_suffix(sentence: str) -> str:
    for separator in [";", ":"]:
        if separator in sentence:
            suffix = sentence.rsplit(separator, 1)[-1].strip()
            if len(suffix.split()) >= 5:
                return suffix
    words = sentence.split()
    return " ".join(words[-min(14, max(7, len(words) // 2)) :])


def lower_first(text: str) -> str:
    if not text:
        return text
    return text[0].lower() + text[1:]


def make_counterfeit_sentence(rng: random.Random, book_sentences: list[str]) -> str:
    """Make a bookish negative by altering or splicing real source sentences."""
    if not book_sentences:
        raise ValueError("book_sentences must not be empty")

    for _ in range(8):
        source = rng.choice(book_sentences)
        replacements = [(old, new) for old, new in COUNTERFEIT_PHRASE_REPLACEMENTS if old in source]
        rng.shuffle(replacements)
        changed = source
        for old, new in replacements[: rng.choice([1, 1, 2])]:
            changed = changed.replace(old, new)
        if changed != source:
            return normalize_sentence(changed)

    for _ in range(8):
        source = rng.choice(book_sentences)
        replacements = [
            (old, new)
            for old, new in COUNTERFEIT_SINGLE_WORD_REPLACEMENTS
            if re.search(rf"\b{re.escape(old)}\b", source, flags=re.IGNORECASE)
        ]
        rng.shuffle(replacements)
        changed = source
        for old, new in replacements[: rng.choice([1, 1, 2])]:
            changed = re.sub(rf"\b{re.escape(old)}\b", new, changed, count=1, flags=re.IGNORECASE)
        if changed != source:
            return normalize_sentence(changed)

    source = rng.choice(book_sentences)
    prefix = sentence_prefix(source).rstrip(".!?")
    ending = rng.choice(COUNTERFEIT_CLAUSE_ENDINGS)
    return normalize_sentence(f"{prefix}, {lower_first(ending)}")


def make_imitation_sentence(
    rng: random.Random,
    difficulty: str = "balanced",
    book_sentences: list[str] | None = None,
) -> str:
    subject = rng.choice(IMITATION_SUBJECTS)
    place = rng.choice(IMITATION_PLACES)
    event = rng.choice(IMITATION_EVENTS)
    explanation = rng.choice(MODERN_EXPLANATIONS)
    if difficulty == "easy":
        return normalize_sentence(
            f"{subject} was feeling confused in {place}, and she tried to understand what the strange moment meant."
        )
    if difficulty == "balanced":
        return normalize_sentence(f"{subject}, standing near {place}, {event}, {explanation}.")
    if difficulty == "near_miss":
        opener = rng.choice(["It seemed to", "There was no use in", "For you see", "Dear, dear"])
        return normalize_sentence(
            f"{opener}, {subject} thought, that {place} had become quite the sort of place where one {event}."
        )
    if difficulty == "counterfeit":
        return make_counterfeit_sentence(rng, book_sentences or split_sentences("all"))
    raise ValueError("difficulty must be 'easy', 'balanced', 'near_miss', or 'counterfeit'")


def make_examples(
    seed: int = 20260616,
    num_examples: int = 128,
    split: str = "train",
    difficulty: str = "balanced",
    book_probability: float = 0.5,
) -> list[dict[str, Any]]:
    if num_examples <= 0:
        raise ValueError("num_examples must be positive")
    if not 0.0 <= book_probability <= 1.0:
        raise ValueError("book_probability must be between 0 and 1")

    rng = random.Random(seed)
    book_sentences = split_sentences(split)
    normalized_book = {normalize_sentence(sentence).lower() for sentence in split_sentences("all")}
    examples: list[dict[str, Any]] = []
    for example_idx in range(num_examples):
        label = "book" if rng.random() < book_probability else "imitation"
        if label == "book":
            sentence = rng.choice(book_sentences)
            family = "book_sentence"
        else:
            sentence = make_imitation_sentence(rng, difficulty=difficulty, book_sentences=book_sentences)
            while normalize_sentence(sentence).lower() in normalized_book:
                sentence = make_imitation_sentence(rng, difficulty=difficulty, book_sentences=book_sentences)
            family = f"imitation_{difficulty}"

        prompt = (
            "Decide whether the sentence below is copied from Lewis Carroll's "
            "public-domain Alice's Adventures in Wonderland, or is a generated "
            "imitation about similar characters and situations. The book text may "
            "have light ASCII punctuation normalization.\n\n"
            f"Sentence:\n\"{sentence}\"\n\n"
            "Return exactly one <result>...</result> tag containing JSON with "
            'exactly two keys: "label" and "confidence". "label" must be either '
            '"book" or "imitation"; "confidence" must be a number from 0.0 to 1.0. '
            "Do not include explanation text."
        )
        answer = {
            "label": label,
            "sentence": sentence,
            "task_family": family,
            "difficulty": difficulty,
            "split": split,
        }
        examples.append(
            {
                "prompt": [{"role": "user", "content": prompt}],
                "answer": json.dumps(answer, sort_keys=True),
                "task": "writing_style_detection",
                "info": {
                    "example_idx": example_idx,
                    "label": label,
                    "task_family": family,
                    "difficulty": difficulty,
                    "split": split,
                    "sentence": sentence,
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


def _expected_from_answer_or_state(answer_or_state: Any) -> dict[str, Any]:
    if isinstance(answer_or_state, str):
        return json.loads(answer_or_state)
    if isinstance(answer_or_state, dict):
        if "label" in answer_or_state:
            return answer_or_state
        if "answer" in answer_or_state and isinstance(answer_or_state["answer"], str):
            return json.loads(answer_or_state["answer"])
    raise TypeError("expected answer JSON string or state-like dict")


def _message_content(message: Any) -> Any:
    if isinstance(message, dict):
        return message.get("content")
    return getattr(message, "content", None)


def _message_role(message: Any) -> Any:
    if isinstance(message, dict):
        return message.get("role")
    return getattr(message, "role", None)


def _completion_text(completion: Any) -> str:
    if isinstance(completion, str):
        return completion
    if isinstance(completion, list):
        assistant_texts = [
            content
            for message in completion
            if _message_role(message) == "assistant"
            for content in [_message_content(message)]
            if isinstance(content, str)
        ]
        return assistant_texts[-1] if assistant_texts else ""
    return ""


def coerce_confidence(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        confidence = float(value)
        if 0.0 <= confidence <= 1.0:
            return confidence
    return None


def completion_diagnostics(completion: Any, answer_or_state: Any) -> dict[str, float]:
    expected = _expected_from_answer_or_state(answer_or_state)
    text = _completion_text(completion)
    candidates = result_candidates(text)
    parsed = parse_result(text)
    predicted_label = parsed.get("label") if parsed else None
    predicted_confidence = coerce_confidence(parsed.get("confidence")) if parsed else None
    expected_label = expected["label"]
    label_valid = predicted_label in LABELS
    schema_valid = (
        parsed is not None
        and set(parsed.keys()) == {"label", "confidence"}
        and label_valid
        and predicted_confidence is not None
    )
    label_exact = label_valid and predicted_label == expected_label
    target_confidence = 0.85 if label_exact else 0.20
    calibration_score = (
        1.0 - min(abs(float(predicted_confidence) - target_confidence) / 0.85, 1.0)
        if predicted_confidence is not None
        else 0.0
    )
    raw_json = 1.0 if parsed is not None and len(candidates) == 0 else 0.0
    return {
        "parseable": 1.0 if parsed is not None else 0.0,
        "exact_one_result": 1.0 if len(candidates) == 1 else 0.0,
        "candidate_count": float(len(candidates)),
        "multi_candidate": 1.0 if len(candidates) > 1 else 0.0,
        "schema_valid": 1.0 if schema_valid else 0.0,
        "label_exact": 1.0 if label_exact else 0.0,
        "book_correct": 1.0 if expected_label == "book" and label_exact else 0.0,
        "imitation_correct": 1.0 if expected_label == "imitation" and label_exact else 0.0,
        "expected_book": 1.0 if expected_label == "book" else 0.0,
        "expected_imitation": 1.0 if expected_label == "imitation" else 0.0,
        "predicted_book": 1.0 if predicted_label == "book" else 0.0,
        "predicted_imitation": 1.0 if predicted_label == "imitation" else 0.0,
        "confidence_in_range": 1.0 if predicted_confidence is not None else 0.0,
        "mean_confidence": float(predicted_confidence) if predicted_confidence is not None else 0.0,
        "calibration_score": calibration_score,
        "overconfident_wrong": (
            1.0 if predicted_confidence is not None and not label_exact and predicted_confidence >= 0.75 else 0.0
        ),
        "underconfident_correct": (
            1.0 if predicted_confidence is not None and label_exact and predicted_confidence < 0.5 else 0.0
        ),
        "raw_json": raw_json,
        "code_fence": 1.0 if "```" in text else 0.0,
        "output_chars": float(len(text)),
    }


def score_completion(completion: Any, answer_or_state: Any) -> float:
    diagnostics = completion_diagnostics(completion, answer_or_state)
    if diagnostics["parseable"] == 0.0:
        return 0.0
    format_score = (
        0.35 * diagnostics["parseable"]
        + 0.35 * diagnostics["exact_one_result"]
        + 0.30 * diagnostics["schema_valid"]
    )
    score = (
        0.70 * diagnostics["label_exact"]
        + 0.20 * format_score
        + 0.10 * diagnostics["calibration_score"]
    )
    score -= 0.10 * diagnostics["overconfident_wrong"]
    score -= 0.05 * diagnostics["code_fence"]
    score -= 0.03 * diagnostics["raw_json"]
    if diagnostics["output_chars"] > 260:
        score -= 0.05
    return clamp(score)


def load_environment(
    seed: int = 20260616,
    num_examples: int = 128,
    split: str = "train",
    difficulty: str = "balanced",
    book_probability: float = 0.5,
    **kwargs: Any,
):
    import verifiers as vf
    from datasets import Dataset

    examples = make_examples(
        seed=seed,
        num_examples=num_examples,
        split=split,
        difficulty=difficulty,
        book_probability=book_probability,
    )

    async def weighted_reward(completion, answer, **kwargs):
        return score_completion(completion, answer)

    async def parseable(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["parseable"]

    async def exact_one_result(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["exact_one_result"]

    async def schema_valid(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["schema_valid"]

    async def label_exact(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["label_exact"]

    async def book_correct(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["book_correct"]

    async def imitation_correct(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["imitation_correct"]

    async def predicted_book(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["predicted_book"]

    async def predicted_imitation(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["predicted_imitation"]

    async def confidence_in_range(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["confidence_in_range"]

    async def mean_confidence(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["mean_confidence"]

    async def calibration_score(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["calibration_score"]

    async def overconfident_wrong(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["overconfident_wrong"]

    async def underconfident_correct(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["underconfident_correct"]

    async def raw_json(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["raw_json"]

    async def output_chars(completion, answer, **kwargs):
        return completion_diagnostics(completion, answer)["output_chars"]

    dataset = Dataset.from_list(examples)
    rubric = vf.Rubric()
    rubric.add_reward_func(weighted_reward, weight=1.0)
    rubric.add_metric(parseable)
    rubric.add_metric(exact_one_result)
    rubric.add_metric(schema_valid)
    rubric.add_metric(label_exact)
    rubric.add_metric(book_correct)
    rubric.add_metric(imitation_correct)
    rubric.add_metric(predicted_book)
    rubric.add_metric(predicted_imitation)
    rubric.add_metric(confidence_in_range)
    rubric.add_metric(mean_confidence)
    rubric.add_metric(calibration_score)
    rubric.add_metric(overconfident_wrong)
    rubric.add_metric(underconfident_correct)
    rubric.add_metric(raw_json)
    rubric.add_metric(output_chars)
    return vf.SingleTurnEnv(dataset=dataset, rubric=rubric, **kwargs)


__all__ = [
    "BOOK_HELDOUT_SENTENCES",
    "BOOK_TRAIN_SENTENCES",
    "completion_diagnostics",
    "make_counterfeit_sentence",
    "make_examples",
    "make_imitation_sentence",
    "normalize_sentence",
    "parse_result",
    "score_completion",
]
