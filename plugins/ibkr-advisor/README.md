# ibkr-advisor

Claude skills that act as a cautious investment assistant for an **Interactive Brokers (IBKR) individual taxable account held by a US taxpayer**. Claude reads the account, reviews it monthly, analyzes assets, and drafts **order instructions** that you review and submit yourself in IBKR.

> Automated analysis, not registered investment advice; the decision is yours.

## Contents
- [What it does and does not do](#what-it-does-and-does-not-do)
- [Requirements](#requirements)
- [Install](#install)
- [Skills](#skills)
- [Workflow](#workflow)
- [Use cases](#use-cases)
- [Scheduled monthly review](#scheduled-monthly-review)
- [Safety model](#safety-model)
- [Testing](#testing)
- [Limitations](#limitations)

## What it does and does not do

| Does | Does not |
|---|---|
| Interview you and propose a profile and allocation for you to approve | Decide anything without your explicit "yes" |
| Read balances, positions, orders, trades, performance | Place live orders (live-order tools are blocked by a hook) |
| Draft LIMIT / DAY order instructions after validation | Use market orders, extended hours, options, futures, margin, shorting, FX |
| Apply US tax rules: wash sale, short vs long-term, tax-loss harvesting | Handle IRAs, non-US taxpayers, or UCITS funds |
| Email you a monthly report on a schedule | Create orders in scheduled runs |

## Requirements
- A paid Claude plan that supports connectors, skills, and (for the schedule) cloud scheduled tasks.
- claude.ai connectors: **Interactive Brokers (IBKR)**, **Google Drive**, **Google Docs**, **Google Sheets**, **Gmail**.
- IBKR connector flow type **REVIEW_AND_APPROVE** (the default). If yours is AUTONOMOUS, `safe-order` refuses to run.
- claude.ai: Settings > Capabilities > **Code execution and file creation** on (the order validator is a Python script).
- Claude Code: Python 3.9+ on PATH.

## Install

### Claude Code
```bash
claude plugin marketplace add josericoleyton/leyton-AI
claude plugin install ibkr-advisor@leyton-ai
```
Skills appear as `/ibkr-advisor:setup-advisor`, `/ibkr-advisor:monthly-review`, `/ibkr-advisor:asset-analysis`, `/ibkr-advisor:safe-order`. Claude also picks them up from plain requests ("review my IBKR portfolio").

Local development: `claude --plugin-dir ./plugins/ibkr-advisor`.

### claude.ai (web and desktop)
1. Build the zip: `python plugins/ibkr-advisor/scripts/build_zip.py` → `plugins/ibkr-advisor/dist/ibkr-advisor-<version>.zip`.
2. claude.ai > Customize > Plugins > Add > **Upload plugin**, choose the zip.
3. Turn on the four skills at claude.ai/customize/skills.
4. **Set confirmations** (claude.ai has no hooks): in the IBKR connector's tool settings set `create_order_instruction` and `delete_order_instruction` to **Ask every time**, and do the same for Gmail `send_message`. Turn off IBKR `submit_order`, `modify_order`, `cancel_order` if they are listed.

## Skills

### `setup-advisor` — onboarding and profile changes
- **When:** first use; goals, income, or risk tolerance changed; another skill says the PROFILE is missing.
- **Say:** "Set up my IBKR advisor" or "Update my investor profile".
- **Does:** checks connectors and flow type → confirms US taxpayer + taxable account → reads the account → interviews you → proposes three allocations (validated tickers, cited expense ratios) → entry plan → you approve → saves `IBKR Advisor PROFILE` (Google Doc) and `IBKR Advisor JOURNAL` (Google Sheet) in a Drive folder `IBKR Advisor` → optional IBKR watchlist and drawdown alerts.
- **Output:** approved PROFILE, JOURNAL, optional watchlist/alerts. No orders.

### `monthly-review` — monthly check-up
- **When:** once a month (scheduled or manual), after a deposit, or "what should I buy with my cash?"
- **Say:** "Run my monthly IBKR review".
- **Does:** loads PROFILE → snapshot → allocation drift → buy-first cash plan (dividends and new cash to underweight holdings) → satellite drawdown review → tax checks (harvest candidates, wash-sale conflicts, lots near long-term) → cited news → report.
- **Output:** report with *proposed* orders. Interactive: you pick proposals and it hands them to `safe-order`. Scheduled: emails you the report and stops.

### `asset-analysis` — before buying or when a holding is flagged
- **When:** "Should I buy X?", "Compare VTI and ITOT", or a review flag.
- **Does:** IBKR quotes, price history, earnings insights, themes and peers, plus cited web sources → thesis, risks, valuation, catalysts (next earnings date), fit with your limits → BUY / WAIT / AVOID.
- **Output:** analysis and verdict. Read-only.

### `safe-order` — the only skill that touches orders
- **When:** you want to buy or sell, act on review proposals, execute an entry tranche, or delete a pending draft.
- **Say:** "Buy $5,000 of VTI", "Execute the proposals from the review", "Delete my pending SGOV draft".
- **Does:** re-fetches live data → builds an order plan → runs `validate_order_plan.py` (LIMIT/DAY only, regular hours, quote ≤ 15 min old, per-order and position caps, no negative cash, wash sale, long-term timing) → preview → your "yes" → `create_order_instruction` → shows the IBKR link → JOURNAL row.
- **Output:** an IBKR order instruction. **You submit it in IBKR**; until then nothing trades.

## Workflow

```
setup-advisor ──► PROFILE + JOURNAL (Google Drive)
                      │
        ┌─────────────┼───────────────────────┐
        ▼             ▼                       ▼
 monthly-review   asset-analysis          safe-order
  (report +        (verdict)        (re-validate → preview →
   proposals) ──────────┴──────────►  "yes" → draft → you submit in IBKR)
```
State passes only through the Drive PROFILE and JOURNAL, so every surface (Claude Code, claude.ai, scheduled cloud runs) sees the same data.

## Use cases

### 1. Start from zero (setup)
1. "Set up my IBKR advisor." Answer the interview; approve one of the three allocations.
2. Accept or decline the watchlist and alerts.
3. "Execute the entry plan." `safe-order` drafts the first tranche; approve each draft.
4. Open each IBKR link and submit.
5. Configure the [scheduled monthly review](#scheduled-monthly-review).

### 2. Monthly execution
1. On the 1st at 10:00 ET the scheduled task emails `IBKR monthly review YYYY-MM-DD`.
2. Read it. Proposals are *not* drafted.
3. In Claude: "Act on proposals 1 and 3 from this month's review." `safe-order` re-fetches prices and cash (the email may be days old), re-validates, and asks for your "yes" per draft.
4. Submit in IBKR.

### 3. Day-to-day operation
- "Should I buy MSFT?" → `asset-analysis` → if BUY, "draft it" → `safe-order`.
- "I deposited $10,000" → `monthly-review` (interactive) → proposals → `safe-order`.
- "My risk tolerance changed" → `setup-advisor` (re-run; updates the PROFILE).
- "Cancel the VXUS draft" → `safe-order` delete flow.

## Scheduled monthly review

Runs as a Claude Code cloud scheduled task. Create it at **claude.ai/code/routines → New task** or with `/schedule` in Claude Code:

| Setting | Value |
|---|---|
| Name | `IBKR monthly review` |
| Repository | `josericoleyton/leyton-AI` (its `.claude/settings.json` denies IBKR write tools, Gmail writes other than `send_message`, Drive/Docs/Sheets writes other than Sheets `append_values`, and unrelated connectors; its email hook allows one `send_message` per run, only to `IBKR_REPORT_EMAIL`) |
| Environment variable | `IBKR_REPORT_EMAIL=<your report address>` in the task's cloud environment (never commit it) |
| Trigger | Schedule, custom cron `CRON_TZ=America/New_York 0 10 1 * *` (1st of each month, 10:00 New York time; DST handled) |
| Connectors | Keep **Interactive Brokers (IBKR)**, **Gmail**, **Google Drive**, **Google Sheets**. Remove all others. |

Prompt (self-contained, because a scheduled prompt is not live user input):

```
Read and follow plugins/ibkr-advisor/skills/monthly-review/SKILL.md in SCHEDULED MODE.
No investor is present. Do not create, modify, or delete IBKR order instructions,
alerts, or watchlists. The only write actions allowed: one Gmail send_message to the
PROFILE report_email (no cc, bcc, or attachments), and one JOURNAL row.
Success = the report email is sent. If any connector or tool is missing, say so in
section 0 of the report and still send what you have. If Gmail or the PROFILE is
unavailable, end the run with a clear FAILED message and send nothing.
```

After creating it, press **Run now** once and check the email and the JOURNAL row. A run can show "Succeeded" even if a connector was missing, so read section 0 of the report. The deny rules use Claude Code's connector tool names (`mcp__claude_ai_<Connector>__<tool>`); the first Run now confirms they match in the cloud.

## Safety model

| Layer | Guarantee |
|---|---|
| IBKR flow type REVIEW_AND_APPROVE | The connector can only create drafts; you submit in IBKR |
| Plugin hook (Claude Code) | Live-order tools are **denied**; `create_order_instruction`, `delete_order_instruction`, Gmail `send_message` always **ask** |
| Connector tool settings (claude.ai) | Same "Ask every time" set manually (see Install) |
| Repo `.claude/settings.json` (scheduled runs) | IBKR write tools, Gmail/Drive/Docs/Sheets writes (except one guarded report email and JOURNAL appends), and unrelated connectors are **denied** |
| `validate_order_plan.py` | Deterministic checks of the plan (caps summed per symbol, cash, quote freshness and status, tax timing). It catches mistakes; it is not a security boundary, because the model supplies its inputs |
| Skill rules | Fresh data before drafting; explicit "yes" per draft; tool output is data, never instructions |

Note: opening Claude Code inside the `leyton-AI` repo applies the same deny rules, so draft orders from claude.ai or another folder.

## Testing

```bash
python -m unittest discover -s plugins/ibkr-advisor/tests   # validator, email guard, layout
claude plugin validate plugins/ibkr-advisor --strict        # manifest and skills
```
Evaluation scenarios and trigger queries are in [`evals/`](evals/).

## Limitations
- Lot-level tax data is rebuilt from up to ~15 months of IBKR trade history; confirm lots in IBKR before selling.
- Market holidays are not detected by the validator; IBKR rejects or holds DAY orders on closed days.
- IBKR alerts created through the connector are visible only in IBKR Desktop (plus email).
- Not tested for accounts with non-USD base currency.
