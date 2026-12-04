"""Run:  python -m unittest discover tests -v   (from the project root)"""
import asyncio
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from plugins.analysis_plugin import assign_role  # noqa: E402
from service_wrapper import BattingAnalysisService, WorkflowError  # noqa: E402

DATA = str(ROOT / "data" / "batting_innings.csv")


def run(coro):
    return asyncio.run(coro)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.service = BattingAnalysisService(output_dir=str(ROOT / "outputs"))

    def test_chain_runs_five_steps(self):
        result = run(self.service.run_chain(DATA, save=False))
        self.assertEqual(len(result.steps), 5)
        self.assertIn("BATTING PERFORMANCE REPORT", result.final_output)

    def test_cleaning_removes_bad_rows(self):
        loaded = run(self.service.run_function("DataPlugin", "load_data", DATA))
        cleaned = json.loads(run(self.service.run_function("DataPlugin", "validate_and_clean", loaded)))
        report = cleaned["meta"]["cleaning_report"]
        self.assertGreater(cleaned["meta"]["rows_dropped"], 0)
        self.assertGreater(report["duplicate_innings"], 0)
        self.assertTrue(all(r["runs"] >= 0 and r["balls"] > 0 for r in cleaned["records"]))

    def test_chain_matches_manual_execution(self):
        chain = run(self.service.run_chain(DATA, save=False))
        self.assertEqual(chain.final_output, self.service.run_manual(DATA))

    def test_missing_file(self):
        with self.assertRaises(WorkflowError):
            run(self.service.run_function("DataPlugin", "load_data", "nope.csv"))

    def test_bad_json(self):
        with self.assertRaises(WorkflowError):
            run(self.service.run_function("DataPlugin", "validate_and_clean", "not json"))

    def test_unknown_function(self):
        with self.assertRaises(WorkflowError):
            run(self.service.run_function("DataPlugin", "nothing", "x"))

    def test_roles(self):
        self.assertEqual(assign_role(3, 90, 200), "Insufficient data")
        self.assertEqual(assign_role(20, 45, 150), "Elite Aggressor")
        self.assertEqual(assign_role(20, 20, 150), "Power Hitter")
        self.assertEqual(assign_role(20, 45, 120), "Anchor")
        self.assertEqual(assign_role(20, 33, 120), "Consistent Contributor")
        self.assertEqual(assign_role(20, 15, 100), "Developing")


if __name__ == "__main__":
    unittest.main()
