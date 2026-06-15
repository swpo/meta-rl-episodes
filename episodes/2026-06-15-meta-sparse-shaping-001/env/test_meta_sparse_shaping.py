import json
import unittest
from types import SimpleNamespace

from meta_sparse_shaping import (
    apply_operation,
    build_trace,
    completion_diagnostics,
    make_examples,
    parse_result,
    score_completion,
)


class MetaSparseShapingTests(unittest.TestCase):
    def test_apply_operation(self):
        values = [3, -1, 4]
        self.assertEqual(apply_operation(values, {"op": "add", "value": 2}), [5, 1, 6])
        self.assertEqual(
            apply_operation(values, {"op": "subtract", "value": 3}),
            [0, -4, 1],
        )
        self.assertEqual(
            apply_operation(values, {"op": "multiply", "value": -2}),
            [-6, 2, -8],
        )
        self.assertEqual(apply_operation(values, {"op": "reverse"}), [4, -1, 3])
        self.assertEqual(
            apply_operation(values, {"op": "rotate_left", "value": 1}),
            [-1, 4, 3],
        )
        self.assertEqual(apply_operation(values, {"op": "sort_asc"}), [-1, 3, 4])

    def test_build_trace(self):
        operations = [
            {"op": "add", "value": 2},
            {"op": "reverse"},
            {"op": "multiply", "value": 3},
        ]
        self.assertEqual(
            build_trace([1, 2], operations),
            [[3, 4], [4, 3], [12, 9]],
        )

    def test_make_examples_deterministic(self):
        first = make_examples(seed=7, num_examples=3)
        second = make_examples(seed=7, num_examples=3)
        self.assertEqual(first, second)
        self.assertIn("<result>", first[0]["prompt"][0]["content"])
        answer = json.loads(first[0]["answer"])
        self.assertEqual(answer["trace"][-1], answer["answer"])

    def test_extended_operation_set_generates(self):
        examples = make_examples(
            seed=8,
            num_examples=24,
            operation_set="extended",
            min_ops=5,
            max_ops=5,
        )
        operations = set()
        for example in examples:
            operations.update(operation["op"] for operation in json.loads(example["info"]["operations_json"]))
        self.assertTrue({"sort_desc", "keep_even", "keep_greater_than"}.intersection(operations))

    def test_parse_result(self):
        parsed = parse_result('<result>{"trace": [[1]], "answer": [1]}</result>')
        self.assertEqual(parsed, {"trace": [[1]], "answer": [1]})
        self.assertEqual(
            parse_result('{"trace": [[1]], "answer": [1]}'),
            {"trace": [[1]], "answer": [1]},
        )
        self.assertIsNone(parse_result("<result>not json</result>"))

    def test_raw_json_gets_format_penalty_not_zero(self):
        example = make_examples(seed=17, num_examples=1, reward_mode="sparse")[0]
        expected = json.loads(example["answer"])
        payload = json.dumps({"trace": expected["trace"], "answer": expected["answer"]})
        tagged = f"<result>{payload}</result>"
        raw = payload
        self.assertLess(score_completion(raw, example["answer"]), score_completion(tagged, example["answer"]))
        self.assertGreater(score_completion(raw, example["answer"]), 0.85)
        diagnostics = completion_diagnostics(raw, example["answer"])
        self.assertEqual(diagnostics["parseable"], 1.0)
        self.assertEqual(diagnostics["exact_one_result"], 0.0)

    def test_sparse_rewards_exact_final_answer(self):
        example = make_examples(seed=9, num_examples=1, reward_mode="sparse")[0]
        expected = json.loads(example["answer"])
        response = f"<result>{json.dumps({'trace': expected['trace'], 'answer': expected['answer']})}</result>"
        self.assertEqual(score_completion(response, example["answer"]), 1.0)

    def test_sparse_gives_no_task_credit_for_trace_only(self):
        example = make_examples(seed=10, num_examples=1, reward_mode="sparse")[0]
        expected = json.loads(example["answer"])
        wrong_answer = list(expected["answer"])
        wrong_answer[0] = wrong_answer[0] + 999 if wrong_answer else 999
        response = f"<result>{json.dumps({'trace': expected['trace'], 'answer': wrong_answer})}</result>"
        score = score_completion(response, example["answer"])
        self.assertLess(score, 0.2)

    def test_shaped_rewards_partial_trace(self):
        example = make_examples(seed=10, num_examples=1, reward_mode="shaped")[0]
        expected = json.loads(example["answer"])
        wrong_answer = list(expected["answer"])
        wrong_answer[0] = wrong_answer[0] + 999 if wrong_answer else 999
        response = f"<result>{json.dumps({'trace': expected['trace'], 'answer': wrong_answer})}</result>"
        score = score_completion(response, example["answer"])
        self.assertGreater(score, 0.35)
        self.assertLess(score, 1.0)

    def test_diagnostics_capture_trace_and_schema(self):
        example = make_examples(seed=11, num_examples=1, reward_mode="shaped")[0]
        expected = json.loads(example["answer"])
        response = f"<result>{json.dumps({'trace': expected['trace'], 'answer': expected['answer']})}</result>"
        diagnostics = completion_diagnostics(response, example["answer"])
        self.assertEqual(diagnostics["parseable"], 1.0)
        self.assertEqual(diagnostics["schema_valid"], 1.0)
        self.assertEqual(diagnostics["final_exact"], 1.0)
        self.assertEqual(diagnostics["trace_step_accuracy"], 1.0)

    def test_candidate_stuffing_penalized(self):
        example = make_examples(seed=12, num_examples=1, reward_mode="shaped")[0]
        expected = json.loads(example["answer"])
        payload = json.dumps({"trace": expected["trace"], "answer": expected["answer"]})
        single = f"<result>{payload}</result>"
        stuffed = f"<result>{payload}</result><result>{payload}</result>"
        self.assertLess(score_completion(stuffed, example["answer"]), score_completion(single, example["answer"]))
        self.assertEqual(completion_diagnostics(stuffed, example["answer"])["multi_candidate"], 1.0)

    def test_score_completion_accepts_message_dicts(self):
        example = make_examples(seed=13, num_examples=1, reward_mode="shaped")[0]
        expected = json.loads(example["answer"])
        response = f"<result>{json.dumps({'trace': expected['trace'], 'answer': expected['answer']})}</result>"
        completion = [{"role": "assistant", "content": response}]
        self.assertEqual(score_completion(completion, example["answer"]), 1.0)

    def test_score_completion_accepts_message_objects(self):
        example = make_examples(seed=14, num_examples=1, reward_mode="shaped")[0]
        expected = json.loads(example["answer"])
        response = f"<result>{json.dumps({'trace': expected['trace'], 'answer': expected['answer']})}</result>"
        completion = [SimpleNamespace(role="assistant", content=response)]
        self.assertEqual(score_completion(completion, example["answer"]), 1.0)

    def test_malformed_output_scores_zero(self):
        example = make_examples(seed=15, num_examples=1, reward_mode="shaped")[0]
        self.assertEqual(score_completion("no result here", example["answer"]), 0.0)

    def test_dataset_arrow_compatible(self):
        try:
            from datasets import Dataset
        except ImportError:
            self.skipTest("datasets is not installed")
        examples = make_examples(seed=16, num_examples=16, operation_set="extended")
        dataset = Dataset.from_list(examples)
        self.assertEqual(len(dataset), 16)


if __name__ == "__main__":
    unittest.main()
