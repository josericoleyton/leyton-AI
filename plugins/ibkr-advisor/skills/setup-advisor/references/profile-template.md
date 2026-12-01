# PROFILE format

The PROFILE Google Doc holds a short human summary followed by one JSON block between marker lines. Other skills parse only the JSON block. Tell the investor that editing the doc by hand can turn straight quotes into curly ones; the skills convert them back, but other typos break the JSON.

```
IBKR Advisor PROFILE
Updated: 2026-12-01 | Tier: moderate | Review: monthly
Summary: Long-term growth, 15+ year horizon, tolerates a 25-30% drop. Core 80% (VTI/VXUS/BND/SGOV), satellite 20%.

BEGIN PROFILE JSON
{
  "version": 1,
  "updated": "2026-12-01",
  "tax_residency": "US",
  "account_type": "individual_taxable",
  "objective": "long_term_growth",
  "horizon_years": 15,
  "drawdown_tolerance_pct": 30,
  "tier": "moderate",
  "report_email": "investor@example.com",
  "timezone": "America/New_York",
  "emergency_fund_external": true,
  "federal_bracket_pct": 24,
  "state_tax_pct": 0,
  "niit_applies": false,
  "other_accounts_buy_same_funds": false,
  "allocation": {
    "core": [
      {"symbol": "VTI", "contract_id_ex": "000000", "target_pct": 30},
      {"symbol": "VXUS", "contract_id_ex": "000000", "target_pct": 10},
      {"symbol": "BND", "contract_id_ex": "000000", "target_pct": 20},
      {"symbol": "SGOV", "contract_id_ex": "000000", "target_pct": 20}
    ],
    "satellite_pct": 20
  },
  "limits": {
    "max_order_pct": 10,
    "max_satellite_position_pct": 5,
    "review_drawdown_pct": 25,
    "tlh_min_loss_usd": 1000,
    "tlh_min_loss_pct": 10
  },
  "tlh_pairs": {"VTI": "ITOT", "VXUS": "IXUS", "BND": "SCHZ"},
  "entry_plan": {"mode": "lump_sum", "tranches": 1, "completed": 0},
  "dividends": "cash",
  "cadence": "monthly",
  "rebalance_band_pct": 5,
  "drive": {"folder_id": "", "profile_doc_id": "", "journal_sheet_id": ""},
  "ibkr": {"watchlist_id": "", "alert_ids": []},
  "interview": {}
}
END PROFILE JSON
```

## Field notes
- Percentages are of total net liquidation value; core `target_pct` values plus `satellite_pct` equal 100.
- `rebalance_band_pct`: a core holding is off-target when it drifts more than this many percentage points.
- `contract_id_ex`: the stringified `underlying_contract_id` from IBKR `search_contracts`. `safe-order` re-checks it on every order.
- `other_accounts_buy_same_funds`: true if an IRA, 401k, or spouse's account buys the same or identical funds (wash-sale risk).
- `niit_applies`: 3.8% net investment income tax (modified AGI above 200,000 USD single / 250,000 USD joint).
- Any holding not in `allocation.core` is satellite.
