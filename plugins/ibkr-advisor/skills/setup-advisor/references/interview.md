# Interview questions

Ask in this order, two or three at a time. Record answers verbatim in the PROFILE `interview` field and fill the structured fields named in brackets.

## Goals
1. What is this money for (long-term growth, income, a purchase, retirement)? [`objective`]
2. When do you expect to need any of it? [`horizon_years`]
3. Will you add money later? If yes, how much and how often?

## Risk tolerance
4. If the portfolio fell 20% in a few months, would you hold, buy more, or sell?
5. What is the largest drop you could watch without selling: 15%, 25%, 35%, more? [`drawdown_tolerance_pct`]
6. Have you lived through a large drop with invested money? What did you do?

## Safety net
7. Do you have an emergency fund outside IBKR covering 3-6 months of expenses? [`emergency_fund_external`]
8. Any high-interest debt?

## Tax context
9. Federal marginal bracket (10/12/22/24/32/35/37%)? State income tax rate? Is your income above the 3.8% investment-income-tax threshold (200,000 USD single / 250,000 USD joint)? [`federal_bracket_pct`, `state_tax_pct`, `niit_applies`]
10. Other investment accounts (401k, IRA, HSA, a spouse's accounts): what do they hold, and do any buy the same funds automatically? [`other_accounts_buy_same_funds`]

## Preferences
11. Any stocks or sectors you want to own in the satellite, or to exclude?
12. Email address for monthly reports and IBKR alerts, and your local time zone (IANA name, e.g. America/New_York). [`report_email`, `timezone`]

## Answer handling
- Answer 5 is the primary input to the risk tier; answers 4 and 6 can lower it one step, never raise it.
- No emergency fund: the entry plan funds it in SGOV before anything else, or the investor confirms it is held elsewhere.
- High-interest debt: say that paying it down usually beats expected market returns, then continue if the investor chooses.
- Other accounts buying the same funds: warn that this can trigger wash sales and that tax-loss harvesting needs coordination.
