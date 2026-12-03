# Risk tiers

Pick the tier from the interview's **Largest drop** answer. **Reaction** and **Experience** can lower it one step, never raise it.

| Parameter | Conservative | Moderate | Aggressive |
|---|---|---|---|
| Tolerable drop | up to 15% | 16-30% | over 30% |
| Equity share (core stocks + satellite) | about 25-30% | about 55-60% | up to 100% |
| Satellite sleeve (`satellite_pct`) | 5% | 20% | 30% |
| Max single satellite position (`max_satellite_position_pct`) | 3% | 5% | 8% |
| Max single order (`max_order_pct`) | 5% | 10% | 15% |
| Satellite review drawdown (`review_drawdown_pct`) | 15% | 25% | 35% |
| Tax-loss harvest threshold | loss > 1,000 USD and > 10% | same | same |
| Entry plan default | 3 monthly tranches | lump sum | lump sum |

Why the equity share: in 2007-2009 US stocks fell about 50-55% peak to trough and international stocks more. A portfolio's worst drop is roughly its equity share × 50%, so a 30% tolerance supports about 60% equity. Show this estimate next to each proposal so the investor can compare it with their answer.

The validator rejects any PROFILE with `max_order_pct` above 15 or `max_satellite_position_pct` above 8 (the Aggressive values), so a tampered PROFILE cannot raise them.

## Starting allocations (percent of NAV; adjust with the investor)

| Tier | VTI (US stocks) | VXUS (intl stocks) | BND (US bonds) | SGOV (T-bills) | Satellite | Est. worst drop |
|---|---|---|---|---|---|---|
| Conservative | 15 | 5 | 35 | 40 | 5 | about 13% |
| Moderate | 30 | 10 | 20 | 20 | 20 | about 30% |
| Aggressive | 50 | 20 | 0 | 0 | 30 | about 50% |

## Tax-loss harvest pairs

Commonly used swaps that track a different index. The IRS has not ruled on which funds are "substantially identical", so present them as common practice, not a guarantee.

| Holding | Swap to | Note |
|---|---|---|
| VTI | ITOT | CRSP US Total Market vs S&P Total Market |
| VXUS | IXUS | FTSE Global All Cap ex US vs MSCI ACWI IMI ex US |
| BND | SCHZ | Bloomberg US Aggregate Float Adjusted vs Bloomberg US Aggregate |
| VOO | VV or SCHX | not IVV (same S&P 500 index) |
| SGOV | none | T-bill funds rarely show meaningful losses |

## Fixed for every tier

These do not vary with risk tolerance because they protect against mistakes rather than express preferences: drafts only with explicit approval, LIMIT + DAY orders, regular hours, whole shares, no negative cash, wash-sale check, long-term-gain warning, no options/futures/margin/shorting/FX, US-listed stocks and US-domiciled ETFs only, no leveraged or inverse funds.
