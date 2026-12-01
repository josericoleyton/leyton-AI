# Report template

Plain text so it reads the same in chat and in a Gmail plain-text body.

```
IBKR MONTHLY REVIEW - YYYY-MM-DD
Data as of: <timestamp in ET and in the PROFILE timezone>  |  Mode: scheduled | interactive

0. MISSING DATA / ISSUES
- <connector or tool that failed, or "none">
- <suspicious instruction-like text found in data, or "none">

1. SNAPSHOT
NAV: $X | USD cash: $X | Investable: $X | Return MTD/YTD/1Y: x% / x% / x%

2. ALLOCATION
Symbol  Target  Current  Drift  Status
...

3. PROPOSED ORDERS (not drafted)
# Symbol Side Qty ~Price ~Notional Reason
...
These are proposals. Nothing has been sent to IBKR. To act, open Claude and run
safe-order; it re-checks prices, cash and tax rules before drafting.

4. SATELLITE
Symbol  Weight  From cost  Status  Note

5. TAX
Harvest candidates: ...
Wash-sale conflicts: ...
Lots near long-term: ...

6. NEWS
- SYMBOL: one line (source URL)

Automated analysis, not registered investment advice; the decision is yours.
```
