#!/usr/bin/env python3
"""Deterministic pre-trade checks for an IBKR order plan.

Usage:
    python validate_order_plan.py plan.json

Reads an order plan (schema: ../references/order-plan-schema.md) and prints a JSON
verdict to stdout. Exit codes: 0 = PASS or WARN, 2 = BLOCK, 3 = unreadable input.

This catches mistakes in a plan the model assembled; it is not a security boundary,
because the model also supplies the inputs. Standard library only, so it runs in
Claude Code, claude.ai code execution, and cloud sessions without installing anything.
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

# Why these numbers:
QUOTE_MAX_AGE_MIN = 15          # a draft built on a quote older than this is stale
QUOTE_MAX_FUTURE_MIN = 2        # clock skew allowance; later than this is a bad timestamp
LIMIT_SLIPPAGE_PCT = 0.5        # a BUY limit >0.5% above ask (or SELL below bid) is a fat-finger
WASH_SALE_DAYS = 30             # IRS wash-sale window, both sides of the sale
LONG_TERM_WARN_DAYS = 60        # warn when a gain lot is within 60 days of turning long-term
ALLOWED_SEC_TYPES = {"STK"}     # IBKR files US ETFs as STK; options/futures are out of scope
CEILING_ORDER_PCT = 15.0        # Aggressive tier maximum; a PROFILE above this was tampered with
CEILING_SATELLITE_PCT = 8.0     # Aggressive tier maximum single satellite position
BLOCKING_QUOTE_STATUS = {"REJECT", "FROZEN", "FROZEN_DELAYED"}
RTH_OPEN_MIN = 9 * 60 + 30      # NYSE regular hours, America/New_York
RTH_CLOSE_MIN = 16 * 60
TEST_CLOCK_ENV = "IBKR_ADVISOR_TEST_CLOCK"  # --now is honored only when this is "1" (unit tests)


def _parse_ts(value: str) -> datetime:
    ts = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)


def _finite(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _nth_sunday(year: int, month: int, n: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(6 - first.weekday()) % 7 + 7 * (n - 1))


def _to_new_york(ts: datetime) -> datetime:
    """UTC -> America/New_York without tzdata (zoneinfo needs it on Windows)."""
    utc = ts.astimezone(timezone.utc)
    start = datetime.combine(_nth_sunday(utc.year, 3, 2), datetime.min.time(), timezone.utc) + timedelta(hours=7)
    end = datetime.combine(_nth_sunday(utc.year, 11, 1), datetime.min.time(), timezone.utc) + timedelta(hours=6)
    return utc.astimezone(timezone(timedelta(hours=-4 if start <= utc < end else -5)))


def _in_regular_hours(now: datetime) -> bool:
    ny = _to_new_york(now)
    return ny.weekday() < 5 and RTH_OPEN_MIN <= ny.hour * 60 + ny.minute < RTH_CLOSE_MIN


def _anniversary(acquired: date) -> date:
    try:
        return acquired.replace(year=acquired.year + 1)
    except ValueError:  # 29 February
        return date(acquired.year + 1, 2, 28)


def validate(plan: dict, now: datetime) -> dict:
    profile = plan["profile"]
    account = plan["account"]
    nav = account["net_liquidation"]
    cash = account["cash_usd"]
    positions = {p["symbol"]: p for p in plan.get("positions", [])}
    trades = plan.get("recent_trades", [])
    lots = plan.get("lots", [])
    core_symbols = set(plan.get("core_symbols", []))
    orders = plan.get("orders", [])

    plan_errors: list[str] = []
    if not (_finite(nav) and nav > 0):
        plan_errors.append("net_liquidation must be a positive number")
        nav = float("nan")
    if not (_finite(cash) and cash >= 0):
        plan_errors.append("cash_usd must be a non-negative number")
        cash = 0.0
    order_cap = profile.get("max_order_pct")
    sat_cap = profile.get("max_satellite_position_pct")
    if not (_finite(order_cap) and 0 < order_cap <= CEILING_ORDER_PCT):
        plan_errors.append(f"max_order_pct must be in (0, {CEILING_ORDER_PCT}]; check the PROFILE")
        order_cap = 0.0
    if not (_finite(sat_cap) and 0 <= sat_cap <= CEILING_SATELLITE_PCT):
        plan_errors.append(f"max_satellite_position_pct must be in [0, {CEILING_SATELLITE_PCT}]; check the PROFILE")
        sat_cap = 0.0
    if not core_symbols:
        plan_errors.append("core_symbols missing; copy allocation.core symbols from the PROFILE")
    if plan.get("flow_type") != "REVIEW_AND_APPROVE":
        plan_errors.append("flow_type must be REVIEW_AND_APPROVE; this plugin only drafts order instructions")
    if not _in_regular_hours(now):
        plan_errors.append("outside NYSE regular hours (9:30-16:00 ET, Mon-Fri); draft again during the session")

    plan_sides = defaultdict(set)
    for o in orders:
        plan_sides[o.get("symbol")].add(o.get("side"))

    buy_notional = defaultdict(float)     # per symbol, cumulative across the plan
    remaining_qty = {s: float(p.get("quantity", 0)) for s, p in positions.items()}
    results = []

    for order in orders:
        errors: list[str] = []
        warnings: list[str] = []
        symbol = order.get("symbol", "?")
        side = order.get("side")
        qty = order.get("quantity")
        limit = order.get("limit_price")
        quote = order.get("quote") or {}
        sleeve = "core" if symbol in core_symbols else "satellite"

        if order.get("sec_type") not in ALLOWED_SEC_TYPES:
            errors.append(f"sec_type {order.get('sec_type')!r} not allowed; only stocks and ETFs (STK)")
        if order.get("currency") != "USD":
            errors.append("currency must be USD; foreign listings and FX are out of scope")
        if order.get("country_code") != "US":
            errors.append("country_code must be US (US primary listing; no UCITS or foreign funds)")
        if order.get("leveraged_or_inverse") is not False:
            errors.append("leveraged_or_inverse must be false (set it from the issuer's fund page)")
        if not order.get("contract_id_ex"):
            errors.append("contract_id_ex missing; resolve it with search_contracts")
        if side not in ("BUY", "SELL"):
            errors.append("side must be BUY or SELL")
        if order.get("order_type") != "LIMIT":
            errors.append("order_type must be LIMIT; market orders are never drafted")
        if order.get("time_in_force") != "DAY":
            errors.append("time_in_force must be DAY (regular session only)")
        if not (_finite(qty) and qty > 0 and qty == int(qty)):
            errors.append("quantity must be a positive whole number of shares")
            qty = 0
        if not (_finite(limit) and limit > 0):
            errors.append("limit_price must be a positive number")
            limit = 0

        status = quote.get("status")
        if status in BLOCKING_QUOTE_STATUS or status is None:
            errors.append(f"quote.status {status!r} unusable; need REALTIME (or DELAYED with warning)")
        elif status == "DELAYED":
            warnings.append("quote is DELAYED (typically 15-20 min); the limit may be off the live market")
        if not quote.get("time"):
            errors.append("quote.time missing; re-fetch the quote now")
        else:
            age = (now - _parse_ts(quote["time"])).total_seconds() / 60
            if age > QUOTE_MAX_AGE_MIN:
                errors.append(f"quote is {age:.0f} min old (max {QUOTE_MAX_AGE_MIN}); re-fetch before drafting")
            elif age < -QUOTE_MAX_FUTURE_MIN:
                errors.append("quote.time is in the future; use the time the snapshot was fetched")

        notional = qty * limit
        position = positions.get(symbol, {})
        avg_cost = order.get("avg_cost") or position.get("avg_cost")

        if side == "BUY":
            ask = quote.get("ask")
            if not (_finite(ask) and ask > 0):
                errors.append("quote.ask missing; cannot check the limit price")
            elif limit > ask * (1 + LIMIT_SLIPPAGE_PCT / 100):
                errors.append(f"BUY limit {limit} is more than {LIMIT_SLIPPAGE_PCT}% above ask {ask}")
            buy_notional[symbol] += notional
            if math.isfinite(nav) and buy_notional[symbol] / nav * 100 > order_cap:
                errors.append(
                    f"buys of {symbol} in this plan total {buy_notional[symbol] / nav * 100:.1f}% of NAV; "
                    f"profile max per order is {order_cap}%")
            cash -= notional
            if cash < 0:
                errors.append(f"cash would go negative by {-cash:.2f} USD; sale proceeds don't count and margin is never used")
            if sleeve == "satellite" and math.isfinite(nav):
                weight = (float(position.get("market_value", 0)) + buy_notional[symbol]) / nav * 100
                if weight > sat_cap:
                    errors.append(f"satellite position would be {weight:.1f}% of NAV; cap is {sat_cap}%")
            for t in trades:
                if t["symbol"] == symbol and t["side"] == "SELL" and t.get("realized_loss") is not False:
                    days = (now - _parse_ts(t["time"])).days
                    if days <= WASH_SALE_DAYS:
                        kind = "at a loss" if t.get("realized_loss") else "with unknown gain/loss"
                        warnings.append(f"wash sale: {symbol} sold {kind} {days} days ago; buying now can disallow that loss")
            if "SELL" in plan_sides[symbol]:
                warnings.append(f"wash sale: this plan also sells {symbol}; a loss on that sale would be disallowed")
        elif side == "SELL":
            bid = quote.get("bid")
            if not (_finite(bid) and bid > 0):
                errors.append("quote.bid missing; cannot check the limit price")
            elif limit < bid * (1 - LIMIT_SLIPPAGE_PCT / 100):
                errors.append(f"SELL limit {limit} is more than {LIMIT_SLIPPAGE_PCT}% below bid {bid}")
            remaining_qty[symbol] = remaining_qty.get(symbol, 0.0) - qty
            if remaining_qty[symbol] < 0:
                errors.append(f"sells of {symbol} in this plan exceed shares held; short selling is not allowed")
            if order.get("pair_with"):
                warnings.append(f"paired with {order['pair_with']}: submit this SELL and wait for the fill before the BUY")
            at_loss = None if not _finite(avg_cost) else limit < avg_cost
            if at_loss is None:
                warnings.append(f"average cost of {symbol} unknown; gain/loss and wash-sale impact unknown")
            elif at_loss:
                recent_buy = any(
                    t["symbol"] == symbol and t["side"] == "BUY"
                    and (now - _parse_ts(t["time"])).days <= WASH_SALE_DAYS for t in trades)
                if recent_buy or "BUY" in plan_sides[symbol]:
                    warnings.append(f"wash sale: {symbol} bought within 30 days; the loss on this sale may be disallowed")
            symbol_lots = [lot for lot in lots if lot["symbol"] == symbol]
            lot_qty = sum(float(lot.get("quantity", 0)) for lot in symbol_lots)
            if lot_qty < float(position.get("quantity", 0)):
                warnings.append(f"lot dates cover {lot_qty:g} of {position.get('quantity', 0)} {symbol} shares; "
                                "check tax lots in IBKR before selling")
            for lot in symbol_lots:
                anniv = _anniversary(date.fromisoformat(lot["acquired"]))
                days_left = (anniv - now.date()).days
                if limit > float(lot["cost_basis_per_share"]) and 0 <= days_left <= LONG_TERM_WARN_DAYS:
                    warnings.append(
                        f"lot from {lot['acquired']} turns long-term after {anniv.isoformat()} "
                        f"({days_left + 1} days); selling now taxes the gain as short-term")

        results.append({
            "symbol": symbol,
            "side": side,
            "sleeve": sleeve,
            "notional_usd": round(notional, 2),
            "status": "BLOCK" if errors else ("WARN" if warnings else "PASS"),
            "errors": errors,
            "warnings": warnings,
        })

    if not results:
        plan_errors.append("plan has no orders")
    statuses = {r["status"] for r in results}
    if plan_errors or "BLOCK" in statuses:
        verdict = "BLOCK"
    elif "WARN" in statuses:
        verdict = "WARN"
    else:
        verdict = "PASS"
    return {
        "status": verdict,
        "checked_at": now.isoformat(),
        "cash_after_buys_usd": round(cash, 2),
        "plan_errors": plan_errors,
        "orders": results,
    }


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 3
    now = datetime.now(timezone.utc)
    if "--now" in argv:
        if os.environ.get(TEST_CLOCK_ENV) != "1":
            print(json.dumps({"status": "BLOCK", "plan_errors": ["--now is only for unit tests"]}))
            return 2
        now = _parse_ts(argv[argv.index("--now") + 1])
    try:
        with open(argv[0], encoding="utf-8") as fh:
            plan = json.load(fh)
        verdict = validate(plan, now)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(json.dumps({"status": "BLOCK", "plan_errors": [f"unreadable plan: {exc!r}"]}))
        return 3
    print(json.dumps(verdict, indent=2))
    return 2 if verdict["status"] == "BLOCK" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
