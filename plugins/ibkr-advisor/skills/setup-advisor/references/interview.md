# Interview questions

Ask in this order, one question per message, offering the lettered options where listed and accepting free text. Record answers verbatim in the PROFILE `interview` field and fill the structured fields named in brackets.

## Goals
1. What is this money for? (a) long-term growth (b) income (c) a purchase (d) retirement [`objective`]
2. When do you expect to need any of it? (a) under 3 years (b) 3-10 years (c) more than 10 years [`horizon_years`]
3. Will you add money later? (a) no (b) yes, monthly (c) yes, occasionally. If yes, roughly how much?

## Risk tolerance
4. If the portfolio fell 20% in a few months, what would you do? (a) sell (b) hold (c) buy more
5. What is the largest drop you could watch without selling? (a) 15% (b) 25% (c) 35% (d) more [`drawdown_tolerance_pct`]
6. Have you lived through a large drop with invested money? (a) no (b) yes, I held or bought (c) yes, I sold

## Safety net
7. Do you have an emergency fund outside IBKR covering 3-6 months of expenses? (a) yes (b) partly (c) no [`emergency_fund_external`]
8. Any high-interest debt (credit cards, personal loans)? (a) no (b) yes

## Tax context
9. Ask as three separate messages:
   - 9a. Federal marginal bracket? (a) 10-12% (b) 22-24% (c) 32-35% (d) 37% (e) not sure [`federal_bracket_pct`]
   - 9b. State income tax rate? (a) none (b) under 5% (c) 5% or more, give the rate [`state_tax_pct`]
   - 9c. Is your income above 200,000 USD single / 250,000 USD joint (3.8% investment-income tax)? (a) no (b) yes (c) not sure [`niit_applies`]
10. Other investment accounts (401k, IRA, HSA, a spouse's accounts): what do they hold, and do any buy the same funds automatically? [`other_accounts_buy_same_funds`]

## Preferences
11. Any stocks or sectors you want to own in the satellite, or to exclude?
12. Email address for monthly reports and IBKR alerts, and your local time zone (IANA name, e.g. America/New_York). [`report_email`, `timezone`]

## Answer handling
- Answer 5 is the primary input to the risk tier; answers 4 and 6 can lower it one step, never raise it.
- No emergency fund: the entry plan funds it in SGOV before anything else, or the investor confirms it is held elsewhere.
- High-interest debt: say that paying it down usually beats expected market returns, then continue if the investor chooses.
- Other accounts buying the same funds: warn that this can trigger wash sales and that tax-loss harvesting needs coordination.
