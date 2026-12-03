# Interview questions

## Format

Ask in **rounds**. One round = every question in one section below, in one message; never put two rounds, or a round plus another question, in one message. **Every question in the setup is numbered Q1, Q2, Q3... in the order it is asked**, including questions outside this list (snapshot confirmation, cash currency, allocation choice, approval). Start at Q1, never skip, reuse, or reserve a number, and keep each number when repeating a question. Choices are plain bullets, never numbered or lettered. Each question carries your recommended answer, worded so "yes" accepts it:

```
Goals

❓ **Q2 - Purpose**: What is this money for?
- long-term growth
- income
- a purchase
- retirement

➡️ Long-term growth: this plugin is built for it.

---

❓ **Q3 - Horizon**: ...

➡️ ...

Reply "yes" to accept every ➡️, or answer by number (for example "Q3: 5 years").
```

- Recommend what the account snapshot or earlier answers suggest. If nothing suggests an answer, recommend the more conservative choice and say why.
- Facts only the investor knows (emergency fund, tax bracket, email) still get a ➡️: the safe default ("not sure", treated conservatively) or the value already seen, such as the account's email. Never invent a personal fact.
- A partial reply settles only the questions it names; repeat the rest in the next message.
- Record answers verbatim in the PROFILE `interview` field (keyed by the topic names below) and fill the structured fields named in brackets.

## Eligibility (step 2)
- **Tax status and account**: US tax resident, individual taxable account / US tax resident also tax resident elsewhere, individual taxable account / IRA or Roth / not a US tax resident. [`tax_residency`, `account_type`]

## Goals
- **Purpose**: long-term growth / income / a purchase / retirement. [`objective`]
- **Horizon**, when any of it may be needed: under 3 years / 3-10 years / more than 10 years. [`horizon_years`]
- **Contributions**: none / monthly / occasionally, with a rough amount.

## Risk tolerance
- **Reaction** if the portfolio fell 20% in a few months: sell / hold / buy more.
- **Largest drop** you could watch without selling: 15% / 25% / 35% / more. [`drawdown_tolerance_pct`]
- **Experience** of a large drop with invested money: none / held or bought / sold.

## Safety net
- **Emergency fund** outside IBKR covering 3-6 months of expenses: yes / partly / no. [`emergency_fund_external`]
- **High-interest debt** (credit cards, personal loans): no / yes.

## Tax context
- **Federal marginal bracket**: 10-12% / 22-24% / 32-35% / 37% / not sure. [`federal_bracket_pct`]
- **State income tax**: none / under 5% / 5% or more, with the rate. [`state_tax_pct`]
- **Income above 200,000 USD single / 250,000 USD joint** (3.8% investment-income tax): no / yes / not sure. [`niit_applies`]
- **Other accounts** (401k, IRA, HSA, a spouse's) that buy the same funds automatically: no / yes, which funds. [`other_accounts_buy_same_funds`]

## Preferences
- **Satellite**: stocks or sectors to own, or to exclude; or none.
- **Report email and time zone** (IANA name, e.g. America/New_York). [`report_email`, `timezone`]

## Answer handling
- **Largest drop** is the primary input to the risk tier; **Reaction** and **Experience** can lower it one step, never raise it.
- No emergency fund: the entry plan funds it in SGOV before anything else, or the investor confirms it is held elsewhere.
- High-interest debt: say that paying it down usually beats expected market returns, then continue if the investor chooses.
- Other accounts buying the same funds: warn that this can trigger wash sales and that tax-loss harvesting needs coordination.
- "Not sure" on the three tax-rate questions: store `null` and say that tax-dollar estimates will be omitted until the investor fills it in.
