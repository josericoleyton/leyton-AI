# Interview questions

## Format

Ask in **rounds**. One round = every question in one section below, in one message. Questions are numbered **Q1 to Q15** across the whole setup and keep their number in every round and in the summary; choices are plain bullets, never numbered or lettered. Each question carries your recommended answer, worded so "yes" accepts it:

```
Round 2 of 6 - Goals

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
- Record answers verbatim in the PROFILE `interview` field (keyed Q1-Q15) and fill the structured fields named in brackets.

## Round 1 - Eligibility (step 2)
Q1. **Tax status and account**: US tax resident, individual taxable account / US tax resident also tax resident elsewhere, individual taxable account / IRA or Roth / not a US tax resident. [`tax_residency`, `account_type`]

## Round 2 - Goals
Q2. **Purpose**: long-term growth / income / a purchase / retirement. [`objective`]
Q3. **Horizon**, when any of it may be needed: under 3 years / 3-10 years / more than 10 years. [`horizon_years`]
Q4. **Contributions**: none / monthly / occasionally, with a rough amount.

## Round 3 - Risk tolerance
Q5. **Reaction** if the portfolio fell 20% in a few months: sell / hold / buy more.
Q6. **Largest drop** you could watch without selling: 15% / 25% / 35% / more. [`drawdown_tolerance_pct`]
Q7. **Experience** of a large drop with invested money: none / held or bought / sold.

## Round 4 - Safety net
Q8. **Emergency fund** outside IBKR covering 3-6 months of expenses: yes / partly / no. [`emergency_fund_external`]
Q9. **High-interest debt** (credit cards, personal loans): no / yes.

## Round 5 - Tax context
Q10. **Federal marginal bracket**: 10-12% / 22-24% / 32-35% / 37% / not sure. [`federal_bracket_pct`]
Q11. **State income tax**: none / under 5% / 5% or more, with the rate. [`state_tax_pct`]
Q12. **Income above 200,000 USD single / 250,000 USD joint** (3.8% investment-income tax): no / yes / not sure. [`niit_applies`]
Q13. **Other accounts** (401k, IRA, HSA, a spouse's) that buy the same funds automatically: no / yes, which funds. [`other_accounts_buy_same_funds`]

## Round 6 - Preferences
Q14. **Satellite**: stocks or sectors to own, or to exclude; or none.
Q15. **Report email and time zone** (IANA name, e.g. America/New_York). [`report_email`, `timezone`]

## Answer handling
- Q6 is the primary input to the risk tier; Q5 and Q7 can lower it one step, never raise it.
- No emergency fund: the entry plan funds it in SGOV before anything else, or the investor confirms it is held elsewhere.
- High-interest debt: say that paying it down usually beats expected market returns, then continue if the investor chooses.
- Other accounts buying the same funds: warn that this can trigger wash sales and that tax-loss harvesting needs coordination.
- "Not sure" on Q10-Q12: store `null` and say that tax-dollar estimates will be omitted until the investor fills it in.
