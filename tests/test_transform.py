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

    def test_run_uses_polled_periods_for_any_profile(self):
        week = {"period": {"kind": "week"}, "totals": {"total_tokens": 100},
                "daily_trend": [{"date": "2026-12-29", "total_tokens": 100}]}
        month = {"period": {"kind": "month"}, "totals": {"total_tokens": 200}}
        for uid in ("11111111-2222-4333-8444-555555555555", "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"):
            for profile in (uid, "https://www.tokentracker.cc/u/" + uid + "?ref=readme"):
                result = t.run({"trmnl": {"plugin_settings": {"custom_fields_values": {"profile": profile}}},
                                "IDX_0": week, "IDX_1": month})
                self.assertEqual(result["month_tokens_display"], "200")
                self.assertEqual(result["daily"][0]["bar_svg_height"], 100)
        with self.assertRaises(ValueError):
            t.run({"trmnl": {"plugin_settings": {"custom_fields_values": {"profile": uid}}}})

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

    def test_daily_cost_and_model_units(self):
        result = t.summarize({
            "totals": {"total_tokens": 1500000000},
            "best_day": {"date": "2026-12-29", "estimated_cost_usd": 242.8049},
            "daily_trend": [{"date": "2026-12-28", "total_tokens": 1000000},
                            {"date": "2026-12-29", "total_tokens": 1499000000},
                            {"date": "2026-12-30", "total_tokens": 0}],
            "models": {"breakdown": [{"model_name": "large", "total_tokens": 1500000000}]}
        })
        self.assertEqual(result["tokens_display"], "1.50B")
        self.assertEqual(result["models"][0]["tokens_display"], "1.50B")
        self.assertEqual([d["cost_display"] for d in result["daily"]], ["—", "$242.80", "$0.00"])
        self.assertEqual(result["daily"][0]["tokens_display"], "1.00M")

    def test_week_month_and_streaks(self):
        week = {"totals": {"total_tokens": 100, "estimated_cost_usd": 2},
                "daily_trend": [{"date": "2026-12-29", "total_tokens": 100},
                                {"date": "2026-12-30", "total_tokens": 0}]}
        month = {"totals": {"total_tokens": 2000000000, "estimated_cost_usd": 20, "active_days": 29},
                 "streak": {"current_days": 29, "longest_days": 29}}
        result = t.combine(week, month)
        self.assertEqual(result["month_tokens_display"], "2.00B")
        self.assertEqual(result["month_streak"], 29)
        self.assertEqual(result["month_longest_streak"], 29)
        self.assertEqual([day["bar_height"] for day in result["daily"]], [52, 0])
        with self.assertRaises(ValueError):
            t.combine(week, {})
