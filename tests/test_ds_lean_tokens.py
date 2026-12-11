import json,random,tempfile,unittest
from pathlib import Path
from website_downloader.design_system import lean_tokens as L
from website_downloader.design_system.extract import limit_values,select_tokens
from website_downloader.design_system.model import canonical_json,new_model,read_model,stable_id,write_model


def use(value, weight=1):
    return {"value": value, "weight": weight}


class ScaleTests(unittest.TestCase):
    def test_near_values_collapse_to_the_most_used_real_value(self):
        uses = [use("16px", 10), use("15.5px", 2), use("1rem", 3), use("24px", 5), use("24.6px", 1), use("auto", 50), use("12%", 9)]
        expected = [("16px", 15), ("24px", 6)]
        for seed in range(8):
            random.Random(seed).shuffle(uses)
            self.assertEqual([(g["value"], g["weight"]) for g in L.consolidate(uses, **L.SPACE)], expected)

    def test_limit_drops_least_used_not_largest(self):
        uses = [use(str(i * 10) + "px", 1 if i == 3 else 5) for i in range(1, 14)]
        sizes = [g["size"] for g in L.consolidate(uses, **L.SPACE)]
        self.assertEqual(len(sizes), 12)
        self.assertNotIn(30, sizes)
        self.assertIn(130, sizes)
        self.assertEqual(sizes, sorted(sizes))

    def test_repetition_adds_weight_never_steps(self):
        self.assertEqual(len(L.consolidate([use("8px")] * 500, **L.SPACE)), 1)

    def test_base_durations_and_names(self):
        self.assertEqual(L.spacing_base([use("8px", 8), use("24px", 8), use("13px", 1)]), 8)
        self.assertEqual(L.spacing_base([use("4px", 8), use("12px", 8)]), 4)
        self.assertIsNone(L.spacing_base([use("7px"), use("13px")]))
        self.assertEqual([g["value"] for g in L.consolidate([use(".2s", 3), use("205ms"), use("1s")], size=L.to_ms, **L.DURATION)], [".2s", "1s"])
        groups = L.consolidate([use(v) for v in ("12px", "14px", "16px", "18px", "24px", "40px", "64px")], **L.TEXT)
        self.assertEqual([n for n, _ in L.name_text_steps(groups, "16px")], ["xs", "sm", "base", "lg", "xl", "2xl", "3xl"])
        self.assertEqual([n for n, _ in L.name_steps(groups[:3])], ["sm", "md", "lg"])


class BudgetTests(unittest.TestCase):
    def token(self, i, value, kind="declared", refs=1):
        return {"id": f"{i:04d}", "property": "color", "value": value, "category": "colors", "kind": kind, "evidence_ids": [str(n) for n in range(refs)]}

    def test_repeated_scopes_do_not_consume_distinct_value_budget(self):
        tokens = [self.token(i, "red") for i in range(100)] + [self.token(200, "blue", refs=2), self.token(201, "green")]
        report = {"issues": []}
        self.assertEqual(len(limit_values(tokens, 3, report)), 102)
        self.assertFalse(report["issues"])
        chosen = limit_values(tokens, 2, report)
        self.assertEqual({t["value"] for t in chosen}, {"red", "blue"})
        self.assertIn("2 de 3", report["issues"][0]["message"])
        self.assertEqual(select_tokens(tokens, 2), select_tokens(list(reversed(tokens)), 2))


class ModelTests(unittest.TestCase):
    def test_round_trip_is_byte_stable_and_invalid_models_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "catalog-model.json"
            model = new_model("limit.example", "Limit")
            model["identity"] = {"b": "é", "a": 1}
            write_model(path, model)
            first = path.read_bytes()
            self.assertNotIn(b"\r", first)
            write_model(path, json.loads(first))
            self.assertEqual(path.read_bytes(), first)
            self.assertEqual(read_model(path), model)
            for broken in ({}, {**model, "schema_version": 9}, {**model, "families": {}}):
                with self.assertRaises(ValueError):
                    write_model(path, broken)
        self.assertEqual(stable_id("variant", "a", {"x": 1, "y": 2}), stable_id("variant", "a", {"y": 2, "x": 1}))
        self.assertEqual(canonical_json({"b": 1, "a": 2}), canonical_json({"a": 2, "b": 1}))


if __name__ == "__main__":
    unittest.main()
