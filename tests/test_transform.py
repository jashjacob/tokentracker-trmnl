import importlib.util
import unittest
from pathlib import Path
spec = importlib.util.spec_from_file_location("transform", Path(__file__).resolve().parents[1] / "plugin/transform.py")
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)


class Tests(unittest.TestCase):
    def test_profile(self):
        self.assertEqual(t.profile_id("https://www.tokentracker.cc/u/" + "11111111-2222-4333-8444-555555555555" + "?ref=readme"), "11111111-2222-4333-8444-555555555555")
        with self.assertRaises(ValueError):
            t.profile_id("https://example.com/")

    def test_summary(self):
        result = t.summarize({"totals": {"total_tokens": 42}, "models": {"breakdown": [{"model_name": str(i)} for i in range(20)]}, "heatmap": ["unused"]})
        self.assertEqual(result["tokens"], 42)
        self.assertEqual(len(result["models"]), 4)
        self.assertNotIn("heatmap", result)

    def test_token_display(self):
        self.assertEqual(t.format_tokens(777530000), "777.53M")
        self.assertEqual(t.format_tokens(1000), "1.00K")
        self.assertEqual(t.format_tokens(0), "0")
        self.assertEqual(t.format_tokens(None), "—")
