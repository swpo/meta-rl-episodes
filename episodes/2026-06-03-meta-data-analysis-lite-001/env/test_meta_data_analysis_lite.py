import json
from types import SimpleNamespace
import unittest

from meta_data_analysis_lite import (
    TASK_FAMILIES,
    TOOL_ROUTING_TASK_FAMILIES,
    analyze_table,
    answer_diagnostics,
    completion_diagnostics,
    load_environment,
    make_examples,
    response_diagnostics,
    score_completion,
    score_result_response,
    selected_result_candidate,
    table_csv,
    tool_policy_diagnostics,
    tool_response_diagnostics,
)


class MetaDataAnalysisLiteTests(unittest.TestCase):
    def test_generation_is_deterministic(self):
        first = make_examples(seed=7, num_examples=4, min_rows=6, max_rows=8)
        second = make_examples(seed=7, num_examples=4, min_rows=6, max_rows=8)
        self.assertEqual(first, second)
        self.assertGreaterEqual(first[0]["info"]["num_rows"], 6)
        self.assertLessEqual(first[0]["info"]["num_rows"], 8)

    def test_all_task_families_generate(self):
        for family in TASK_FAMILIES:
            examples = make_examples(
                seed=11,
                num_examples=3,
                min_rows=6,
                max_rows=6,
                task_families=[family],
            )
            self.assertEqual(examples[0]["info"]["task_family"], family)
            self.assertIn("Question:", examples[0]["prompt"][0]["content"])

    def test_tool_routing_task_families_generate(self):
        for family in TOOL_ROUTING_TASK_FAMILIES:
            examples = make_examples(
                seed=11,
                num_examples=3,
                min_rows=8,
                max_rows=8,
                task_families=[family],
                tools_enabled=True,
            )
            self.assertEqual(examples[0]["info"]["task_family"], family)
            self.assertEqual(examples[0]["info"]["tool_policy"], "avoid")
            self.assertEqual(examples[0]["info"]["tool_supported"], False)

    def test_task_family_alias_expands_tool_routing_mix(self):
        examples = make_examples(
            seed=31,
            num_examples=32,
            min_rows=8,
            max_rows=8,
            task_families="base,tool_routing",
        )
        families = {example["info"]["task_family"] for example in examples}
        self.assertTrue(families.intersection(TASK_FAMILIES))
        self.assertTrue(families.intersection(TOOL_ROUTING_TASK_FAMILIES))

    def test_distractor_columns_are_in_csv(self):
        example = make_examples(
            seed=32,
            num_examples=1,
            distractor_columns=True,
        )[0]
        csv_text = table_csv(example["info"]["rows"])
        self.assertIn("warehouse", csv_text.splitlines()[0])
        self.assertIn("priority", csv_text.splitlines()[0])
        self.assertIn("batch_score", csv_text.splitlines()[0])

    def test_no_tool_mode_does_not_require_tool(self):
        example = make_examples(
            seed=35,
            num_examples=1,
            task_families=["sum_revenue_by_product"],
            tools_enabled=False,
        )[0]
        expected = json.loads(example["answer"])
        response = f"<result>{json.dumps({'answer': expected['answer']})}</result>"
        completion = [{"role": "assistant", "content": response}]
        self.assertEqual(example["info"]["tool_policy"], "optional")
        self.assertEqual(score_completion(completion, example["answer"]), 1.0)

    def test_mixed_task_families_are_arrow_compatible(self):
        try:
            from datasets import Dataset
        except Exception as exc:
            self.skipTest(f"datasets unavailable: {exc}")
        examples = make_examples(seed=11, num_examples=32, min_rows=8, max_rows=12)
        dataset = Dataset.from_list(examples)
        self.assertEqual(len(dataset), 32)

    def test_analyze_table_answers_generated_questions(self):
        for family in TASK_FAMILIES:
            example = make_examples(
                seed=21,
                num_examples=1,
                min_rows=8,
                max_rows=8,
                task_families=[family],
            )[0]
            expected = json.loads(example["answer"])
            result = analyze_table(
                table_csv(example["info"]["rows"]),
                example["info"]["question"],
            )
            self.assertNotIn("error", result)
            self.assertEqual(result["answer"], expected["answer"])
            self.assertEqual(result["task_family"], family)

    def test_analyze_table_reports_invalid_question(self):
        example = make_examples(seed=22, num_examples=1)[0]
        result = analyze_table(table_csv(example["info"]["rows"]), "Who won?")
        self.assertIn("error", result)

    def test_analyze_table_reports_unsupported_lookup_question(self):
        example = make_examples(
            seed=33,
            num_examples=1,
            task_families=["lookup_product_by_row"],
        )[0]
        result = analyze_table(
            table_csv(example["info"]["rows"]),
            example["info"]["question"],
        )
        self.assertIn("error", result)

    def test_tool_enabled_prompt_mentions_tool(self):
        example = make_examples(seed=23, num_examples=1, tools_enabled=True)[0]
        self.assertIn("analyze_table tool", example["prompt"][0]["content"])
        self.assertIn("at most once", example["prompt"][0]["content"])
        self.assertEqual(example["info"]["tools_enabled"], True)

    def test_load_environment_can_return_tool_env(self):
        try:
            import datasets  # noqa: F401
            import verifiers  # noqa: F401
        except Exception as exc:
            self.skipTest(f"tool env dependencies unavailable: {exc}")
        env = load_environment(num_examples=4, tools=True, max_tool_turns=2)
        self.assertIn("ToolEnv", type(env).__name__)

    def test_exact_numeric_json_scores_one(self):
        example = make_examples(
            seed=12,
            num_examples=1,
            task_families=["sum_revenue_by_product"],
        )[0]
        expected = json.loads(example["answer"])
        response = f"<result>{json.dumps({'answer': expected['answer']})}</result>"
        self.assertEqual(score_result_response(response, expected), 1.0)

    def test_exact_string_json_scores_one(self):
        example = make_examples(
            seed=13,
            num_examples=1,
            task_families=["max_region_revenue"],
        )[0]
        expected = json.loads(example["answer"])
        response = f"<result>{json.dumps({'answer': expected['answer']})}</result>"
        self.assertEqual(score_result_response(response, expected), 1.0)

    def test_malformed_output_returns_zero(self):
        example = make_examples(seed=14, num_examples=1)[0]
        expected = json.loads(example["answer"])
        self.assertEqual(score_result_response(None, expected), 0.0)
        self.assertEqual(score_result_response("not a result", expected), 0.0)

    def test_close_numeric_answer_gets_partial_credit(self):
        expected = {"answer": 100, "answer_type": "number"}
        response = '<result>{"answer": 90}</result>'
        score = score_result_response(response, expected)
        self.assertGreater(score, 0.8)
        self.assertLess(score, 1.0)

    def test_json_outside_tag_has_format_penalty(self):
        expected = {"answer": 25, "answer_type": "number"}
        score = score_result_response('{"answer": 25}', expected)
        self.assertGreater(score, 0.8)
        self.assertLess(score, 1.0)

    def test_extra_key_has_schema_penalty(self):
        expected = {"answer": 25, "answer_type": "number"}
        score = score_result_response(
            '<result>{"answer": 25, "scratch": "computed"}</result>',
            expected,
        )
        self.assertGreater(score, 0.9)
        self.assertLess(score, 1.0)

    def test_penalizes_multiple_candidates_and_selects_last(self):
        expected = {"answer": 25, "answer_type": "number"}
        good_then_bad = '<result>{"answer": 25}</result><result>{"answer": 0}</result>'
        bad_then_good = '<result>{"answer": 0}</result><result>{"answer": 25}</result>'
        self.assertLess(
            score_result_response(good_then_bad, expected),
            score_result_response(bad_then_good, expected),
        )
        self.assertLess(score_result_response(bad_then_good, expected), 1.0)

    def test_completion_scores_answer_signature(self):
        example = make_examples(
            seed=15,
            num_examples=1,
            task_families=["lookup_product_by_row"],
        )[0]
        expected = json.loads(example["answer"])
        completion = [
            {
                "role": "assistant",
                "content": f"<result>{json.dumps({'answer': expected['answer']})}</result>",
            }
        ]
        self.assertEqual(score_completion(completion, example["answer"]), 1.0)

    def test_completion_accepts_message_objects(self):
        example = make_examples(
            seed=16,
            num_examples=1,
            task_families=["lookup_product_by_row"],
        )[0]
        expected = json.loads(example["answer"])
        completion = [
            SimpleNamespace(
                role="assistant",
                content=f"<result>{json.dumps({'answer': expected['answer']})}</result>",
            )
        ]
        self.assertEqual(score_completion(completion, example["answer"]), 1.0)

    def test_completion_diagnostics_read_last_assistant_message(self):
        completion = [
            {"role": "assistant", "content": '<result>{"answer": 1}</result>'},
            {"role": "user", "content": "ignored"},
            {
                "role": "assistant",
                "content": '<result>{"answer": 2}</result><result>{"answer": 3}</result>',
            },
        ]
        diagnostics = completion_diagnostics(completion)
        self.assertEqual(diagnostics["candidate_count"], 2.0)
        self.assertEqual(diagnostics["multi_candidate"], 1.0)

    def test_answer_diagnostics_report_exact_and_error(self):
        completion = [{"role": "assistant", "content": '<result>{"answer": 95}</result>'}]
        diagnostics = answer_diagnostics(
            completion,
            json.dumps({"answer": 100, "answer_type": "number"}),
        )
        self.assertEqual(diagnostics["exact_answer"], 0.0)
        self.assertEqual(diagnostics["numeric_abs_error"], 5.0)
        self.assertEqual(diagnostics["answer_score"], 0.95)

    def test_selected_candidate_handles_single_tag_with_extra_json(self):
        selected = selected_result_candidate(
            '<result>{"scratch": 1} {"answer": 4}</result>'
        )
        self.assertEqual(selected[0]["answer"], 4)

    def test_response_diagnostics_track_format(self):
        diagnostics = response_diagnostics(
            '```json\n<result>{"answer": 1}</result>\n```'
        )
        self.assertEqual(diagnostics["parseable"], 1.0)
        self.assertEqual(diagnostics["exact_one_result"], 1.0)
        self.assertEqual(diagnostics["code_fence"], 1.0)

    def test_tool_response_diagnostics(self):
        completion = [
            {"role": "tool", "content": "{'answer': 4}"},
            {"role": "tool", "content": "{'error': 'bad csv'}"},
        ]
        diagnostics = tool_response_diagnostics(completion)
        self.assertEqual(diagnostics["tool_response_count"], 2.0)
        self.assertEqual(diagnostics["tool_error_count"], 1.0)

    def test_tool_policy_penalizes_unnecessary_tool_call(self):
        example = make_examples(
            seed=34,
            num_examples=1,
            task_families=["lookup_product_by_row"],
            tools_enabled=True,
        )[0]
        expected = json.loads(example["answer"])
        response = f"<result>{json.dumps({'answer': expected['answer']})}</result>"
        no_tool_completion = [{"role": "assistant", "content": response}]
        unnecessary_tool_completion = [
            {"role": "assistant", "content": "[tool call]"},
            {"role": "tool", "content": "{'error': 'unsupported'}"},
            {"role": "assistant", "content": response},
        ]
        self.assertEqual(score_completion(no_tool_completion, example["answer"]), 1.0)
        self.assertLess(
            score_completion(unnecessary_tool_completion, example["answer"]),
            1.0,
        )
        diagnostics = tool_policy_diagnostics(
            unnecessary_tool_completion,
            example["answer"],
        )
        self.assertEqual(diagnostics["unnecessary_tool_call"], 1.0)
        self.assertEqual(diagnostics["tool_policy_match"], 0.0)

    def test_tool_policy_marks_recommended_tool_use(self):
        example = make_examples(
            seed=35,
            num_examples=1,
            task_families=["sum_revenue_by_product"],
            tools_enabled=True,
        )[0]
        expected = json.loads(example["answer"])
        response = f"<result>{json.dumps({'answer': expected['answer']})}</result>"
        completion = [
            {"role": "assistant", "content": "[tool call]"},
            {"role": "tool", "content": "{'answer': 4}"},
            {"role": "assistant", "content": response},
        ]
        diagnostics = tool_policy_diagnostics(completion, example["answer"])
        self.assertEqual(diagnostics["tool_policy_recommended"], 1.0)
        self.assertEqual(diagnostics["tool_policy_match"], 1.0)

    def test_tool_policy_penalizes_missed_recommended_tool(self):
        example = make_examples(
            seed=36,
            num_examples=1,
            task_families=["sum_revenue_by_product"],
            tools_enabled=True,
        )[0]
        expected = json.loads(example["answer"])
        response = f"<result>{json.dumps({'answer': expected['answer']})}</result>"
        no_tool_completion = [{"role": "assistant", "content": response}]
        tool_completion = [
            {"role": "assistant", "content": "[tool call]"},
            {"role": "tool", "content": "{'answer': 4}"},
            {"role": "assistant", "content": response},
        ]
        self.assertLess(
            score_completion(no_tool_completion, example["answer"]),
            score_completion(tool_completion, example["answer"]),
        )
        diagnostics = tool_policy_diagnostics(no_tool_completion, example["answer"])
        self.assertEqual(diagnostics["missed_recommended_tool"], 1.0)
        self.assertEqual(diagnostics["tool_policy_match"], 0.0)


if __name__ == "__main__":
    unittest.main()
