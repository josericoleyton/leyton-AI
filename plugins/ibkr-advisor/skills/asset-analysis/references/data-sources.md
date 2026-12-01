# Data sources

Use the narrowest call that answers the question; reuse data already fetched in this conversation.

## Company (stock)
| Need | Tool |
|---|---|
| Price, change, 52-week range, dividend yield, 1y/3y/5y performance | IBKR `get_price_snapshot` with `last`, `bid_ask`, `misc_statistics`, `dividend_yield`, `cumulative_perf_1y`, `cumulative_perf_3y`, `cumulative_perf_5y`, `historical_vol` |
| Trend | IBKR `get_price_history`, `security_type: STK`, `period: TWO_YEARS`, `step: ONE_WEEK`, `outside_rth: false` |
| Earnings: last recap, next preview, date | IBKR `search_earnings_insights` then `get_earnings_insight` with the returned id (never guess an id) |
| Sectors, trends, peers | IBKR `get_company_themes` (`max_themes: 5`, `max_companies: 5`) |
| Products, competitors, geography | IBKR `get_company_connections` with `include: ["company_info"]` |
| Valuation (P/E, forward P/E, EV/EBITDA, FCF yield), balance sheet | Web: company investor-relations site or SEC filings (10-K/10-Q at sec.gov) first; financial data sites second. Cite URLs. |
| Material news (last 90 days) | Web search; cite URLs |

## ETF
| Need | Tool |
|---|---|
| Price, performance, total net assets, yield | IBKR `get_price_snapshot` with `last`, `bid_ask`, `total_net_assets`, `dividend_yield`, `cumulative_perf_1y`, `cumulative_perf_5y`, `avg_90d_usd_volume` |
| Expense ratio, index, domicile, top holdings, distribution policy | Issuer website (Vanguard, iShares, Schwab, SPDR, State Street) - cite the fund page |
| Overlap with current holdings | Compare issuer top-10 holdings with PROFILE holdings |
| Tracking and liquidity | `avg_90d_usd_volume`; bid/ask spread from `bid_ask` |

## Catalysts
- Next earnings date: from `search_earnings_insights` preview.
- Ex-dividend date, index rebalances, product events: issuer or company IR page.
