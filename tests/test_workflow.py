import tempfile
import unittest
from pathlib import Path

from scitrail.bench import FAMILY_QUERIES, STEPS, SourceIndex, load_cases, probe
from scitrail.engine import Memory, json_write, render
from scitrail.model import BACKUP, PRIMARY, Ledger, QuotaExhausted
from scitrail.score import equal, expected, load_gold, score_case


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        self.case = load_cases("dev")[0]
        self.gold = load_gold()
        self.values = expected(self.case, self.gold)
        self.index = SourceIndex(self.case)

    def write_run(self, directory, wrong=None, stale=False):
        memory = Memory(self.case.scope, not stale)
        citations = {}
        steps = []
        for step, (role, slot, _) in enumerate(STEPS, start=1):
            evidence = self.index.stage(step) | self.index.search(
                list(FAMILY_QUERIES["nano"][step - 1]) + (["probe"] if slot == "config" else [])
            )
            citations.update(evidence)
            if slot:
                tags = list(evidence)
                value = wrong if slot == "config" and wrong is not None else self.values[slot]
                memory.put(slot, {"v": value, "e": tags}, step)
                if slot == "config" and stale:
                    memory.put(slot, {"v": 2, "e": tags}, step)
            steps.append({"step": step, "memory": memory.cursor(), "calls": [], "signals": []})
        render(directory, self.case, memory, citations)
        json_write(directory / "trace.json", {
            "mode": "mixed", "steps": steps, "evidence": citations, "completed": True, "switches": [],
        })

    def test_development_gold_and_stale_diagram(self):
        self.assertEqual(probe(self.case)["block_count"], 2)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            self.write_run(path)
            self.assertTrue(score_case(path, self.case, self.gold)["success"])
            self.write_run(path, wrong=6)
            wrong = score_case(path, self.case, self.gold)
            self.assertFalse(wrong["success"])
            self.assertFalse(wrong["facts"]["config"])
            self.write_run(path, wrong=6, stale=True)
            stale = score_case(path, self.case, self.gold)
            self.assertFalse(stale["success"])
            self.assertTrue(stale["facts"]["config"])
            self.assertIn("config@1", stale["stale"]["architecture.mmd"])
            self.write_run(path)
            graph = path / "architecture.mmd"
            graph.write_text(graph.read_text(encoding="utf-8").replace("config: 2", "config: 12"), encoding="utf-8")
            self.assertFalse(score_case(path, self.case, self.gold)["success"])

    def test_dependent_revision(self):
        mem = Memory(self.case.scope)
        mem.put("config", {"v": 6, "e": ["source"]}, 3)
        mem.put("model", {"v": "GPT", "e": ["source"]}, 7)
        mem.put("forward", {"v": "causal_attention", "e": ["source"]}, 8)
        mem.put("config", {"v": 2, "e": ["probe"]}, 13)
        self.assertEqual(set(mem.active()), {"config"})
        self.assertEqual(set(mem.draft), {"config"})

    def test_quota_releases_usage_and_switches(self):
        with tempfile.TemporaryDirectory() as folder:
            ledger = Ledger(Path(folder) / "ledger.sqlite3", 100)
            self.assertEqual(ledger.choose(100), PRIMARY)
            hold = ledger.reserve(PRIMARY, 90)
            self.assertEqual(ledger.choose(20), BACKUP)
            ledger.close(hold, 6, "settled")
            self.assertEqual(ledger.choose(90), PRIMARY)
            ledger.exhaust(PRIMARY)
            self.assertEqual(ledger.choose(100), BACKUP)
            ledger.reserve(BACKUP, 100)
            with self.assertRaises(QuotaExhausted):
                ledger.choose(1)

    def test_all_formal_cases_have_explicit_config_gold(self):
        cases = load_cases("formal")
        self.assertEqual(len(cases), 12)
        for c in cases:
            with self.subTest(case=c.id):
                self.assertEqual(probe(c)["value"], self.gold[c.id]["config"])

    def test_qualified_symbol_spellings(self):
        self.assertTrue(equal("np.memmap", "memmap"))
        self.assertTrue(equal("F.cross_entropy", "cross_entropy"))
        self.assertFalse(equal("get_batch", "memmap"))


if __name__ == "__main__":
    unittest.main()
