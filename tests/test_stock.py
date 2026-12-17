import io
import json
import os
import re
import sys
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from stock_simulator.cli import main as cli_main  # noqa: E402
from stock_simulator.core import (  # noqa: E402
    DEMAND_FACTORS, analyze, chart_svg, demo_scenarios, simulate)
from stock_simulator.web import PAGE  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
BASE = {"name": "X", "demandPerDay": 10, "leadDays": 2, "onHand": 1000,
        "orderQty": 50, "reorderPoint": 0, "holdingCostPerUnitDay": 0.1,
        "orderCost": 20, "stockoutCostPerUnit": 5, "unitCost": 3}


class TestStock(unittest.TestCase):
    def test_demo_four_scenarios_and_recommendation(self):
        s = analyze(demo_scenarios())
        self.assertEqual([r["name"] for r in s["scenarios"]],
                         ["Lean", "Balanced", "Safe", "Bulk saver"])
        self.assertEqual(s["recommended"], "Safe")
        self.assertTrue(s["recommendedMeetsTarget"])
        lean = s["scenarios"][0]
        self.assertLess(lean["serviceLevel"], 0.95)
        safe = s["scenarios"][2]
        self.assertEqual(safe["serviceLevel"], 1.0)
        self.assertEqual(safe["totalCost"], 502.16)

    def test_deterministic(self):
        self.assertEqual(analyze(demo_scenarios()), analyze(demo_scenarios()))

    def test_no_orders_when_stock_covers_demand(self):
        r = simulate(BASE)
        total_demand = 10 * sum(DEMAND_FACTORS[d % 7] for d in range(30))
        self.assertEqual(r["orders"], 0)
        self.assertEqual(r["serviceLevel"], 1.0)
        self.assertAlmostEqual(r["totalDemand"], total_demand, places=2)
        self.assertAlmostEqual(r["endingStock"], 1000 - total_demand,
                               places=2)
        self.assertEqual(r["stockoutUnits"], 0)
        self.assertEqual(len(r["daily"]), 30)

    def test_arrival_after_lead_days_and_stockout(self):
        r = simulate(dict(BASE, onHand=0, reorderPoint=10, orderQty=100))
        # day 1: order placed, demand 10 unmet; day 2: 10.8 unmet;
        # day 3: 100 units arrive before demand.
        self.assertEqual(r["daily"][0]["ordered"], 100)
        self.assertEqual(r["daily"][0]["stockout"], 10)
        self.assertEqual(r["daily"][1]["arrivals"], 0)
        self.assertEqual(r["daily"][2]["arrivals"], 100)
        self.assertGreaterEqual(r["stockoutUnits"], 20.8)
        self.assertLess(r["serviceLevel"], 1.0)
        self.assertAlmostEqual(
            r["stockoutCost"], r["stockoutUnits"] * 5, places=1)

    def test_zero_lead_arrives_same_day(self):
        r = simulate(dict(BASE, onHand=0, reorderPoint=10, orderQty=100,
                          leadDays=0))
        self.assertEqual(r["daily"][0]["arrivals"], 100)
        self.assertEqual(r["daily"][0]["stockout"], 0)

    def test_cost_breakdown_sums_to_total(self):
        for r in analyze(demo_scenarios())["scenarios"]:
            self.assertAlmostEqual(
                r["holdingCost"] + r["orderingCost"] + r["stockoutCost"],
                r["totalCost"], places=2)
            self.assertAlmostEqual(
                r["purchaseCost"], r["unitsOrdered"] * 12, places=2)

    def test_recommendation_prefers_service_target(self):
        cheap_bad = dict(BASE, name="CheapBad", onHand=0, orderQty=0,
                         reorderPoint=0, stockoutCostPerUnit=0.01)
        pricey_good = dict(BASE, name="PriceyGood", onHand=1000)
        s = analyze([cheap_bad, pricey_good])
        self.assertEqual(s["recommended"], "PriceyGood")
        self.assertTrue(s["recommendedMeetsTarget"])

    def test_recommendation_fallback_when_none_meets_target(self):
        a = dict(BASE, name="A", onHand=0, orderQty=0)
        b = dict(BASE, name="B", onHand=0, orderQty=0,
                 stockoutCostPerUnit=1)
        s = analyze([a, b])
        self.assertFalse(s["recommendedMeetsTarget"])
        self.assertEqual(s["recommended"], "B")  # cheaper stockouts

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            analyze([])
        with self.assertRaises(ValueError):
            simulate(dict(BASE, demandPerDay=-1))
        with self.assertRaises(ValueError):
            simulate(dict(BASE, leadDays=1.5))
        with self.assertRaises(ValueError):
            simulate({k: v for k, v in BASE.items() if k != "orderCost"})
        with self.assertRaises(ValueError):
            simulate(dict(BASE, name="  "))
        with self.assertRaises(ValueError):
            analyze([BASE, dict(BASE)])  # duplicate name

    def test_chart_deterministic_and_recommended(self):
        svg = chart_svg()
        self.assertEqual(svg, chart_svg())
        self.assertIn("Safe", svg)
        self.assertIn("#c084fc", svg)

    def test_cli_demo_json_and_version(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(cli_main(["demo", "--json"]), 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(data["recommended"], "Safe")
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(cli_main(["--version"]), 0)
        self.assertIn("ara1214 1.0.0", buf.getvalue())
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(cli_main(["demo", "--lang", "es"]), 0)
        self.assertIn("Simulador de Inventario", buf.getvalue())

    def test_trilingual_page(self):
        for needle in ["en:{", "pt:{", "es:{", "localStorage",
                       "ara1214-lang", 'data-lang="en"', 'data-lang="pt"',
                       'data-lang="es"']:
            self.assertIn(needle, PAGE)
        keys = ["title", "subtitle", "kpiRecommended", "kpiTotal",
                "kpiService", "kpiEnding", "hero", "heroHint", "cards",
                "cardsHint", "tryTitle", "tryHint", "simulate", "limits",
                "inventory", "demand", "badge", "totalCost", "holding",
                "ordering", "stockout", "service", "orders", "ending",
                "average", "ok", "err"]
        for key in keys:
            self.assertEqual(
                len(re.findall(r"(?<![A-Za-z])" + key + r':"', PAGE)), 3, key)

    def test_readmes(self):
        for f in ["README.md", "README.pt-BR.md", "README.es.md"]:
            with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
                txt = fh.read()
            for link in ["README.pt-BR.md", "README.es.md",
                         "assets/demo.gif", "assets/print.png",
                         "assets/grafico.svg", "502.16"]:
                self.assertIn(link, txt, f)

    def test_example_file_matches_demo(self):
        with open(os.path.join(ROOT, "exemplo/cenarios.json"),
                  encoding="utf-8") as fh:
            s = analyze(json.load(fh)["scenarios"])
        self.assertEqual(s["recommended"], "Safe")
        self.assertEqual(len(s["scenarios"]), 4)


if __name__ == "__main__":
    unittest.main()
