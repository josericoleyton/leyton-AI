"""Run from the repo root: python -m unittest discover -s plugins/ibkr-advisor/tests"""

import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "safe-order" / "scripts" / "validate_order_plan.py"
sys.path.insert(0, str(SCRIPT.parent))
from validate_order_plan import validate  # noqa: E402

# Tuesday 2026-12-01 10:05 ET (EST, UTC-5)
NOW = datetime(2026, 12, 1, 15, 5, tzinfo=timezone.utc)
FRESH = "2026-12-01T15:00:00Z"

ORDER = {
    "symbol": "SGOV", "contract_id_ex": "123", "sec_type": "STK", "currency": "USD",
    "country_code": "US", "leveraged_or_inverse": False,
    "side": "BUY", "quantity": 10, "order_type": "LIMIT", "limit_price": 100.5, "time_in_force": "DAY",
    "quote": {"bid": 100.4, "ask": 100.5, "last": 100.45, "status": "REALTIME", "time": FRESH},
}
BASE = {
    "flow_type": "REVIEW_AND_APPROVE",
    "core_symbols": ["VTI", "VXUS", "SGOV"],
    "profile": {"tier": "moderate", "max_order_pct": 10, "max_satellite_position_pct": 5},
    "account": {"net_liquidation": 100000, "cash_usd": 20000},
    "positions": [
        {"symbol": "VTI", "quantity": 100, "market_value": 30000, "avg_cost": 250},
        {"symbol": "MSFT", "quantity": 30, "market_value": 3000, "avg_cost": 120},
    ],
    "recent_trades": [],
    "lots": [
        {"symbol": "VTI", "acquired": "2025-01-10", "quantity": 100, "cost_basis_per_share": 250},
        {"symbol": "MSFT", "acquired": "2024-05-01", "quantity": 30, "cost_basis_per_share": 120},
    ],
    "orders": [ORDER],
}
SELL_QUOTE = {"bid": 300, "ask": 300.1, "status": "REALTIME", "time": FRESH}


def plan(**overrides):
    p = copy.deepcopy(BASE)
    p["orders"][0].update(overrides)
    return p


def order(**overrides):
    o = copy.deepcopy(ORDER)
    o.update(overrides)
    return o


def errors(v, i=0):
    return " | ".join(v["orders"][i]["errors"] + v["plan_errors"])


def warnings(v, i=0):
    return " | ".join(v["orders"][i]["warnings"])


class OrderShape(unittest.TestCase):
    def test_clean_buy_passes(self):
        v = validate(plan(), NOW)
        self.assertEqual(v["status"], "PASS", v)
        self.assertEqual(v["orders"][0]["sleeve"], "core")

    def test_market_order_blocked(self):
        self.assertIn("LIMIT", errors(validate(plan(order_type="MARKET"), NOW)))

    def test_options_blocked(self):
        self.assertEqual(validate(plan(sec_type="OPT"), NOW)["status"], "BLOCK")

    def test_non_day_tif_blocked(self):
        self.assertEqual(validate(plan(time_in_force="OVT"), NOW)["status"], "BLOCK")

    def test_fractional_quantity_blocked(self):
        self.assertIn("whole number", errors(validate(plan(quantity=0.5), NOW)))

    def test_nan_values_blocked(self):
        self.assertEqual(validate(plan(limit_price=float("nan")), NOW)["status"], "BLOCK")
        self.assertEqual(validate(plan(quantity=float("nan")), NOW)["status"], "BLOCK")
        p = plan()
        p["account"]["net_liquidation"] = float("nan")
        self.assertEqual(validate(p, NOW)["status"], "BLOCK")

    def test_foreign_or_ucits_listing_blocked(self):
        self.assertIn("currency", errors(validate(plan(currency="EUR"), NOW)))
        self.assertIn("country_code", errors(validate(plan(country_code="IE"), NOW)))

    def test_leveraged_or_unknown_blocked(self):
        self.assertEqual(validate(plan(leveraged_or_inverse=True), NOW)["status"], "BLOCK")
        p = plan()
        del p["orders"][0]["leveraged_or_inverse"]
        self.assertEqual(validate(p, NOW)["status"], "BLOCK")


class Quotes(unittest.TestCase):
    def test_stale_quote_blocked(self):
        q = dict(ORDER["quote"], time="2026-12-01T14:00:00Z")
        self.assertIn("min old", errors(validate(plan(quote=q), NOW)))

    def test_future_quote_blocked(self):
        q = dict(ORDER["quote"], time="2026-12-01T16:00:00Z")
        self.assertIn("future", errors(validate(plan(quote=q), NOW)))

    def test_missing_ask_blocked(self):
        q = dict(ORDER["quote"])
        del q["ask"]
        self.assertIn("ask missing", errors(validate(plan(quote=q), NOW)))

    def test_buy_limit_far_above_ask_blocked(self):
        self.assertIn("above ask", errors(validate(plan(limit_price=102), NOW)))

    def test_frozen_or_missing_status_blocked(self):
        for status in ("FROZEN", "FROZEN_DELAYED", "REJECT", None):
            q = dict(ORDER["quote"], status=status)
            self.assertEqual(validate(plan(quote=q), NOW)["status"], "BLOCK", status)

    def test_delayed_status_warns(self):
        q = dict(ORDER["quote"], status="DELAYED")
        self.assertIn("DELAYED", warnings(validate(plan(quote=q), NOW)))


class Limits(unittest.TestCase):
    def test_order_above_max_pct_blocked(self):
        self.assertIn("of NAV", errors(validate(plan(quantity=110), NOW)))  # 11% of NAV

    def test_split_buys_cannot_dodge_order_cap(self):
        p = plan(quantity=60)  # 6% each, 12% total
        p["orders"].append(copy.deepcopy(p["orders"][0]))
        v = validate(p, NOW)
        self.assertEqual(v["orders"][0]["status"], "PASS")
        self.assertIn("total", errors(v, 1))

    def test_satellite_cap_blocked(self):
        v = validate(plan(symbol="AAPL", quantity=60), NOW)  # 6,030 USD = 6%
        self.assertEqual(v["orders"][0]["sleeve"], "satellite")
        self.assertIn("satellite position", errors(v))

    def test_split_satellite_buys_cannot_dodge_cap(self):
        p = plan(symbol="AAPL", quantity=40)  # 4% + 4%
        p["orders"].append(copy.deepcopy(p["orders"][0]))
        self.assertIn("satellite position", errors(validate(p, NOW), 1))

    def test_sleeve_comes_from_core_symbols_not_the_model(self):
        v = validate(plan(symbol="AAPL", quantity=60, sleeve="core"), NOW)
        self.assertIn("satellite position", errors(v))

    def test_tampered_profile_limits_blocked(self):
        p = plan()
        p["profile"]["max_order_pct"] = 100
        self.assertIn("max_order_pct", errors(validate(p, NOW)))
        p = plan()
        p["profile"]["max_satellite_position_pct"] = 50
        self.assertIn("max_satellite_position_pct", errors(validate(p, NOW)))

    def test_negative_cash_blocked(self):
        p = plan(quantity=95)
        p["account"]["cash_usd"] = 5000
        self.assertIn("negative", errors(validate(p, NOW)))

    def test_cash_is_cumulative_across_orders(self):
        p = plan(quantity=90)
        p["orders"].append(order(symbol="VXUS", quantity=90))
        p["account"]["cash_usd"] = 15000
        v = validate(p, NOW)
        self.assertEqual(v["orders"][0]["status"], "PASS")
        self.assertIn("negative", errors(v, 1))

    def test_sale_proceeds_do_not_fund_buys(self):
        p = plan(symbol="VTI", side="SELL", quantity=20, limit_price=300, quote=SELL_QUOTE)
        p["orders"].append(order(quantity=50))  # 5,025 USD
        p["account"]["cash_usd"] = 1000
        self.assertIn("negative", errors(validate(p, NOW), 1))

    def test_missing_core_symbols_blocked(self):
        p = plan()
        del p["core_symbols"]
        self.assertIn("core_symbols", errors(validate(p, NOW)))

    def test_autonomous_flow_blocked(self):
        p = plan()
        p["flow_type"] = "AUTONOMOUS"
        self.assertEqual(validate(p, NOW)["status"], "BLOCK")


class Hours(unittest.TestCase):
    def test_weekend_blocked(self):
        saturday = datetime(2026, 12, 5, 15, 5, tzinfo=timezone.utc)
        q = dict(ORDER["quote"], time="2026-12-05T15:00:00Z")
        self.assertIn("regular hours", errors(validate(plan(quote=q), saturday)))

    def test_after_close_dst_aware(self):
        # 2026-07-01 20:30 UTC = 16:30 EDT -> closed; 13:35 UTC = 9:35 EDT -> open
        closed = datetime(2026, 7, 1, 20, 30, tzinfo=timezone.utc)
        opened = datetime(2026, 7, 1, 13, 35, tzinfo=timezone.utc)
        q = dict(ORDER["quote"], time="2026-07-01T20:29:00Z")
        self.assertEqual(validate(plan(quote=q), closed)["status"], "BLOCK")
        q = dict(ORDER["quote"], time="2026-07-01T13:34:00Z")
        self.assertEqual(validate(plan(quote=q), opened)["status"], "PASS")


class Sells(unittest.TestCase):
    def test_sell_more_than_held_blocked(self):
        v = validate(plan(symbol="VTI", side="SELL", quantity=101, limit_price=300, quote=SELL_QUOTE), NOW)
        self.assertIn("short selling", errors(v))

    def test_split_sells_cannot_go_short(self):
        p = plan(symbol="VTI", side="SELL", quantity=60, limit_price=300, quote=SELL_QUOTE)
        p["orders"].append(copy.deepcopy(p["orders"][0]))
        v = validate(p, NOW)
        self.assertNotIn("short", errors(v, 0))
        self.assertIn("short selling", errors(v, 1))

    def test_missing_bid_blocked(self):
        v = validate(plan(symbol="VTI", side="SELL", quantity=1, limit_price=300,
                          quote={"ask": 300.1, "status": "REALTIME", "time": FRESH}), NOW)
        self.assertIn("bid missing", errors(v))

    def test_pair_with_warns_to_fill_sell_first(self):
        v = validate(plan(symbol="VTI", side="SELL", quantity=1, limit_price=300, quote=SELL_QUOTE,
                          pair_with="ITOT"), NOW)
        self.assertIn("wait for the fill", warnings(v))


class Tax(unittest.TestCase):
    def test_wash_sale_warning_on_rebuy(self):
        p = plan(symbol="VTI")
        p["recent_trades"] = [{"symbol": "VTI", "side": "SELL", "time": "2026-11-20T15:00:00Z", "realized_loss": True}]
        v = validate(p, NOW)
        self.assertEqual(v["status"], "WARN")
        self.assertIn("wash sale", warnings(v))

    def test_sale_with_gain_does_not_warn_wash_sale(self):
        p = plan(symbol="VTI")
        p["recent_trades"] = [{"symbol": "VTI", "side": "SELL", "time": "2026-11-20T15:00:00Z", "realized_loss": False}]
        self.assertEqual(validate(p, NOW)["status"], "PASS")

    def test_wash_sale_within_same_plan(self):
        p = plan(symbol="VTI", side="SELL", quantity=10, limit_price=200,
                 quote={"bid": 200, "ask": 200.1, "status": "REALTIME", "time": FRESH})
        p["orders"].append(order(symbol="VTI", quantity=1, limit_price=200.1,
                                 quote={"bid": 200, "ask": 200.1, "status": "REALTIME", "time": FRESH}))
        v = validate(p, NOW)
        self.assertIn("wash sale", warnings(v, 0))
        self.assertIn("wash sale", warnings(v, 1))

    def test_sell_uses_position_avg_cost_when_order_lacks_it(self):
        p = plan(symbol="VTI", side="SELL", quantity=10, limit_price=200,
                 quote={"bid": 200, "ask": 200.1, "status": "REALTIME", "time": FRESH})
        p["recent_trades"] = [{"symbol": "VTI", "side": "BUY", "time": "2026-11-25T15:00:00Z"}]
        self.assertIn("wash sale", warnings(validate(p, NOW)))

    def test_unknown_cost_warns(self):
        p = plan(symbol="VTI", side="SELL", quantity=1, limit_price=300, quote=SELL_QUOTE)
        del p["positions"][0]["avg_cost"]
        self.assertIn("unknown", warnings(validate(p, NOW)))

    def test_long_term_warning(self):
        p = plan(symbol="VTI", side="SELL", quantity=10, limit_price=300, quote=SELL_QUOTE)
        p["lots"][0]["acquired"] = "2026-01-15"
        v = validate(p, NOW)
        self.assertEqual(v["status"], "WARN")
        self.assertIn("long-term", warnings(v))

    def test_long_term_leap_year_anniversary(self):
        # Bought 2023-03-01; on 2024-03-01 (day 366, leap span) it is still short-term.
        leap_now = datetime(2024, 3, 1, 15, 5, tzinfo=timezone.utc)
        q = dict(SELL_QUOTE, time="2024-03-01T15:00:00Z")
        p = plan(symbol="VTI", side="SELL", quantity=10, limit_price=300, quote=q)
        p["lots"][0]["acquired"] = "2023-03-01"
        self.assertIn("long-term after 2024-03-01", warnings(validate(p, leap_now)))

    def test_long_term_already_reached_no_warning(self):
        p = plan(symbol="VTI", side="SELL", quantity=10, limit_price=300, quote=SELL_QUOTE)
        self.assertEqual(validate(p, NOW)["status"], "PASS")

    def test_incomplete_lots_warn(self):
        p = plan(symbol="VTI", side="SELL", quantity=1, limit_price=300, quote=SELL_QUOTE)
        p["lots"][0]["quantity"] = 40
        self.assertIn("lot dates cover 40", warnings(validate(p, NOW)))


class Cli(unittest.TestCase):
    def run_cli(self, data, now="2026-12-01T15:05:00Z", test_clock=True):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "plan.json"
            f.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
            env = dict(os.environ)
            env.pop("IBKR_ADVISOR_TEST_CLOCK", None)
            if test_clock:
                env["IBKR_ADVISOR_TEST_CLOCK"] = "1"
            args = [sys.executable, "-I", str(SCRIPT), str(f)] + (["--now", now] if now else [])
            return subprocess.run(args, capture_output=True, text=True, env=env)

    def test_exit_codes(self):
        self.assertEqual(self.run_cli(plan()).returncode, 0)
        self.assertEqual(self.run_cli(plan(order_type="MARKET")).returncode, 2)
        self.assertEqual(self.run_cli("{not json").returncode, 3)

    def test_now_flag_refused_outside_tests(self):
        r = self.run_cli(plan(), test_clock=False)
        self.assertEqual(r.returncode, 2)
        self.assertIn("only for unit tests", r.stdout)


if __name__ == "__main__":
    unittest.main()
