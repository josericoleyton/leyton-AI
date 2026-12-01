# Order plan schema

Input to `scripts/validate_order_plan.py`. All money in USD; numbers must be finite. Timestamps ISO 8601 with offset or `Z`.

```json
{
  "flow_type": "REVIEW_AND_APPROVE",
  "core_symbols": ["VTI", "VXUS", "BND", "SGOV"],
  "profile": {
    "tier": "moderate",
    "max_order_pct": 10,
    "max_satellite_position_pct": 5
  },
  "account": {
    "net_liquidation": 100000.0,
    "cash_usd": 20000.0
  },
  "positions": [
    {"symbol": "VTI", "quantity": 100, "market_value": 30000.0, "avg_cost": 250.0}
  ],
  "recent_trades": [
    {"symbol": "VTI", "side": "SELL", "time": "2026-11-20T15:00:00Z", "realized_loss": true}
  ],
  "lots": [
    {"symbol": "VTI", "acquired": "2025-01-10", "quantity": 100, "cost_basis_per_share": 250.0}
  ],
  "orders": [
    {
      "symbol": "SGOV",
      "contract_id_ex": "123456",
      "sec_type": "STK",
      "currency": "USD",
      "country_code": "US",
      "leveraged_or_inverse": false,
      "side": "BUY",
      "quantity": 10,
      "order_type": "LIMIT",
      "limit_price": 100.50,
      "time_in_force": "DAY",
      "avg_cost": null,
      "pair_with": null,
      "quote": {"bid": 100.40, "ask": 100.50, "last": 100.45, "status": "REALTIME", "time": "2026-12-01T15:00:00Z"}
    }
  ]
}
```

## Where each field comes from
| Field | Source |
|---|---|
| `flow_type` | IBKR `get_flow_type` |
| `core_symbols` | PROFILE `allocation.core[].symbol`; the validator derives core vs satellite from this list |
| `profile.*` | PROFILE `tier` and `limits` (the validator rejects values above the Aggressive ceilings: 15% per order, 8% per satellite position) |
| `account.net_liquidation` | IBKR `get_account_summary` |
| `account.cash_usd` | USD entry of IBKR `get_account_balances`, minus pending instruction and working BUY notional |
| `positions` | IBKR `get_account_positions` |
| `recent_trades` | IBKR `get_account_trades` `DAYS_30`; `realized_loss` = sale price below average cost, `null` if unknown |
| `lots` | Rebuilt from ~15 months of trades; a shortfall versus shares held produces a warning |
| `orders[].contract_id_ex`, `currency`, `country_code` | IBKR `search_contracts` (exact symbol, US primary listing) |
| `orders[].leveraged_or_inverse` | Issuer fund page; `false` for ordinary stocks |
| `orders[].avg_cost` | Optional; falls back to the position's `avg_cost` |
| `orders[].pair_with` | For a tax-loss-harvest SELL: the symbol bought after the fill |
| `orders[].quote` | IBKR `get_price_snapshot`: `bid-ask`, `last`, `top-status`, and the time of the call |

## Verdict
`status`: `PASS` (draft allowed), `WARN` (draft allowed; every warning goes in the preview), `BLOCK` (no draft). Exit code 0 for PASS/WARN, 2 for BLOCK, 3 for unreadable input.

Checks are cumulative across the plan: buys of one symbol are summed against the per-order and satellite caps, sells of one symbol against shares held, and buys against `cash_usd` only (sale proceeds are not counted).
