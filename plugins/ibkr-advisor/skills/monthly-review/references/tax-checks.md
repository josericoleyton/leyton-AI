# Tax checks (US individual taxable account)

## Lot dates
IBKR positions give an average cost, not lots. Rebuild approximate lots from the six trade periods fetched in step 2 (about 15 months). Lots older than that are "acquired before <earliest date>, likely long-term". Say in the report that exact lots should be confirmed in IBKR's tax-lot view before selling, and that IBKR sells lots by the account's lot-matching method unless the investor picks lots when submitting.

## Long-term date
A lot is long-term when sold after the one-year anniversary of its purchase (bought 2025-03-10 → long-term from 2026-03-11). For a lot bought on 29 February, use 28 February of the next year as the anniversary.

## Tax-loss harvest candidates
A position qualifies when the unrealized loss is above `tlh_min_loss_usd` AND above `tlh_min_loss_pct` of cost, so small positions are not churned.
For each candidate propose: sell, then buy the `tlh_pairs` swap with the proceeds after the sale fills (the validator does not count sale proceeds as cash).
List the candidate as "blocked by wash sale" if the same or a substantially identical security was bought in the last 30 days.
Note the earliest date the original symbol can be bought back: 31 days after the sale.
Treasury-bill ETFs (SGOV, BIL) rarely have meaningful losses; skip them.

## Wash sale (30 days before and after)
A loss is disallowed if a substantially identical security is bought within 30 days before or after the sale. This includes:
- purchases in the investor's IRA, 401k, or a spouse's accounts (IRS Rev. Rul. 2008-5), including automatic contributions; ask about those before proposing a harvest;
- other share classes of the same fund (VTI ETF and VTSAX mutual fund);
- reinvested dividends (this plan keeps dividends as cash).
Swap pairs such as VTI → ITOT track different indexes and are a common practice, but the IRS has not ruled on them; say so in the report.

## Long-term gain timing
For any SELL proposal on a lot with a gain within 60 days of its long-term date, show that date and the estimated tax difference using `federal_bracket_pct`, `state_tax_pct`, and `niit_applies` from the PROFILE.

## Dividends
Dividends arrive as cash (`dividends: cash`) and join investable cash.
