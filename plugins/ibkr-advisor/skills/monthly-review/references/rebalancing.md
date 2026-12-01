# Rebalancing and cash plan

NAV below means IBKR net liquidation value, which already includes cash.

## Drift table
For each core holding: current weight = market value / NAV × 100. Drift = current − target (percentage points). Satellite sleeve weight = sum of non-core holdings.

| Symbol | Target % | Current % | Drift pp | Status |
|---|---|---|---|---|

Status: `ok` when |drift| ≤ `rebalance_band_pct`, otherwise `under` or `over`.

## Investable cash
investable = USD cash − notional of pending order instructions − notional of working BUY orders.
If `emergency_fund_external` is false, SGOV is filled to its target first.

## Entry plan tranche
While `entry_plan.completed < entry_plan.tranches`, this month's budget is investable / (tranches − completed). This is the single formula for tranche size; setup shows the same calculation.

## Buy-first allocation
New cash goes to the most underweight core holdings first, because buying underweights rebalances without realizing gains (no tax).

1. Each core holding's dollar gap = target % × NAV / 100 − market value.
2. Allocate the budget to positive gaps, largest first, until it runs out.
3. Convert to whole shares at the current ask, rounding down. Leftover under one share stays as cash.
4. Satellite buys are proposed only if the investor named a candidate and `asset-analysis` returned BUY.

## When selling is proposed
Only when a holding is `over` by more than 2 × `rebalance_band_pct` and the budget cannot fix it by buying other holdings. Estimate the tax impact under the account's lot-matching method (often FIFO) and tell the investor they can choose specific lots when submitting in IBKR; the connector's order instruction has no lot field.

## Output
A proposal list: `symbol, side, quantity, approx price, notional, reason, tranche (yes/no)`. Quantities are suggestions; `safe-order` recalculates them from live quotes.
