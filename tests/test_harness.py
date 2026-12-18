"""Tests that the harness itself behaves correctly (run with: python -m unittest)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from evaluate import HERE, evaluate  # noqa: E402

PROBLEMS = HERE / "problems"


class HarnessTests(unittest.TestCase):
    def test_reference_solutions_pass_everything(self):
        report = evaluate(PROBLEMS, HERE / "candidates" / "reference")
        for item in report:
            self.assertEqual(item["passed"], item["total"], item["id"])

    def test_flawed_solutions_are_caught(self):
        report = evaluate(PROBLEMS, HERE / "candidates" / "flawed")
        for item in report:
            self.assertLess(item["passed"], item["total"], item["id"])

    def test_infinite_loop_times_out(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "second_largest.py").write_text(
                "def second_largest(nums):\n    while True:\n        pass\n")
            report = evaluate(PROBLEMS, d, timeout=1)
        item = next(r for r in report if r["id"] == "second_largest")
        self.assertEqual(item["passed"], 0)
        self.assertIn("timeout", item["results"][0]["error"])

    def test_syntax_error_and_missing_file_do_not_crash_evaluator(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "merge_intervals.py").write_text("def merge_intervals(:\n")
            report = evaluate(PROBLEMS, d)
        by_id = {r["id"]: r for r in report}
        self.assertEqual(by_id["merge_intervals"]["passed"], 0)
        self.assertEqual(by_id["is_valid_ipv4"]["passed"], 0)

    def test_input_mutation_does_not_leak_between_tests(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "merge_intervals.py").write_text(
                "def merge_intervals(iv):\n    iv.sort()\n    return [list(x) for x in iv]\n")
            report = evaluate(PROBLEMS, d)
        item = next(r for r in report if r["id"] == "merge_intervals")
        self.assertEqual(item["total"], 7)  # ran every test despite mutation


if __name__ == "__main__":
    unittest.main()
