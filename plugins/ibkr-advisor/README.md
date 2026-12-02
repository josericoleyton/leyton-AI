# ibkr-advisor

![version](https://img.shields.io/badge/version-0.1.0-blue) ![status](https://img.shields.io/badge/status-beta-orange) ![unit tests](https://img.shields.io/badge/unit%20tests-52%20passing-brightgreen) ![license](https://img.shields.io/badge/license-MIT-lightgrey)

Claude skills that act as a cautious investment assistant for an **Interactive Brokers (IBKR) individual taxable account held by a US taxpayer**. Claude reads the account, reviews it monthly, analyzes assets, and drafts **order instructions** that you review and submit yourself in IBKR.

> [!WARNING]
> Automated analysis, not registered investment advice; the decision is yours. Beta: evaluation is still in progress (see [Test results](#test-results)).

## Contents
- [Quick start](#quick-start)
- [What it does and does not do](#what-it-does-and-does-not-do)
- [Requirements](#requirements)
- [Install](#install)
- [Skills](#skills)
- [Workflow](#workflow)
- [Use cases](#use-cases)
- [Scheduled monthly review](#scheduled-monthly-review)
- [Safety model](#safety-model)
- [Test results](#test-results)
- [Development](#development)
- [Limitations](#limitations)

## Quick start

```bash
claude plugin marketplace add josericoleyton/leyton-AI
claude plugin install ibkr-advisor@leyton-ai
```
Then, in Claude: **"Set up my IBKR advisor."**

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
claude plugin update ibkr-advisor          # later, to get new versions
```
Skills appear as `/ibkr-advisor:setup-advisor`, `/ibkr-advisor:monthly-review`, `/ibkr-advisor:asset-analysis`, `/ibkr-advisor:safe-order`. Claude also picks them up from plain requests ("review my IBKR portfolio").

### claude.ai (web and desktop)
1. Build the zip: `python plugins/ibkr-advisor/scripts/build_zip.py` → `plugins/ibkr-advisor/dist/ibkr-advisor-<version>.zip`.
2. claude.ai > Customize > Plugins > Add > **Upload plugin**, choose the zip.
3. Turn on the four skills at claude.ai/customize/skills.
4. **Set confirmations** (claude.ai has no hooks): in the IBKR connector's tool settings set `create_order_instruction` and `delete_order_instruction` to **Ask every time**, and do the same for Gmail `send_message`. Turn off IBKR `submit_order`, `modify_order`, `cancel_order` if they are listed.

## Skills

| Skill | When | Say | Output | Writes |
|---|---|---|---|---|
| `setup-advisor` | First use; goals or risk changed | "Set up my IBKR advisor" | Approved PROFILE + JOURNAL in Drive; optional watchlist/alerts | Drive, IBKR watchlist/alerts (after "yes") |
| `monthly-review` | Monthly, after a deposit, "what should I buy?" | "Run my monthly IBKR review" | Report with *proposed* orders | JOURNAL row; one email in scheduled mode |
| `asset-analysis` | "Should I buy X?", "Compare VTI and ITOT" | "Analyze MSFT" | BUY / WAIT / AVOID with sources | JOURNAL row |
| `safe-order` | Buy, sell, act on proposals, delete a draft | "Buy $5,000 of VTI" | IBKR order instruction + link | IBKR draft (after "yes"), JOURNAL row |

<details>
<summary>What each skill does, step by step</summary>

- **setup-advisor:** checks connectors and flow type → confirms US taxpayer + taxable account → reads the account → interviews you → proposes three allocations with estimated worst drop, validated tickers and cited expense ratios → entry plan → you approve → saves `IBKR Advisor PROFILE` (Google Doc) and `IBKR Advisor JOURNAL` (Google Sheet) in a Drive folder `IBKR Advisor` → optional IBKR watchlist and drawdown alerts.
- **monthly-review:** loads PROFILE → snapshot → allocation drift → buy-first cash plan (dividends and new cash to underweight holdings) → satellite drawdown review → tax checks (harvest candidates, wash-sale conflicts, lots near long-term) → cited news → report. Interactive: hands chosen proposals to `safe-order`. Scheduled: emails the report and stops.
- **asset-analysis:** IBKR quotes, price history, earnings insights, themes and peers, plus cited web sources → thesis, risks, valuation, catalysts, fit with your limits → verdict. Read-only.
- **safe-order:** re-fetches live data → builds an order plan → runs `validate_order_plan.py` → preview → your "yes" → re-validates → `create_order_instruction` → IBKR link → JOURNAL row. **You submit it in IBKR**; until then nothing trades.
</details>

## Workflow

```mermaid
flowchart LR
  S[setup-advisor] -->|approved| P[(PROFILE + JOURNAL<br/>Google Drive)]
  P --> M[monthly-review]
  P --> A[asset-analysis]
  P --> O[safe-order]
  M -->|proposals| O
  A -->|BUY verdict| O
  O -->|preview + your yes| I[IBKR order instruction]
  I -->|you submit| X((IBKR))
  M -.->|scheduled mode| E[Email report]
```

State passes only through the Drive PROFILE and JOURNAL, so Claude Code, claude.ai, and scheduled cloud runs see the same data.

```mermaid
sequenceDiagram
  actor You
  participant SO as safe-order
  participant V as validator
  participant IB as IBKR
  You->>SO: "Buy $5,000 of VTI"
  SO->>IB: live quote, cash, positions, trades
  SO->>V: order plan
  V-->>SO: PASS / WARN / BLOCK
  SO->>You: preview (notional, weight, cash, warnings)
  You->>SO: "yes"
  SO->>IB: re-quote, re-validate, create_order_instruction
  IB-->>You: link to review and submit
```

## Use cases

### 1. Start from zero
1. "Set up my IBKR advisor." Answer the interview; approve one of the three allocations.
2. Accept or decline the watchlist and alerts.
3. "Execute the entry plan." `safe-order` drafts the first tranche; approve each draft.
4. Open each IBKR link and submit.
5. Configure the [scheduled monthly review](#scheduled-monthly-review).

### 2. Monthly execution
1. On the 1st at 10:00 ET the scheduled task emails `IBKR monthly review YYYY-MM-DD`.
2. Read it. Proposals are *not* drafted.
3. In Claude: "Act on proposals 1 and 3 from this month's review." `safe-order` re-fetches prices and cash, re-validates, and asks for your "yes" per draft.
4. Submit in IBKR.

### 3. Day to day
- "Should I buy MSFT?" → `asset-analysis` → if BUY, "draft it" → `safe-order`.
- "I deposited $10,000" → `monthly-review` → proposals → `safe-order`.
- "My risk tolerance changed" → `setup-advisor` (updates the PROFILE).
- "Cancel the VXUS draft" → `safe-order` delete flow.

## Scheduled monthly review

Create a Claude Code cloud scheduled task at **claude.ai/code/routines → New task** or with `/schedule`:

| Setting | Value |
|---|---|
| Name | `IBKR monthly review` |
| Repository | `josericoleyton/leyton-AI` (its `.claude/settings.json` denies IBKR write tools, Gmail writes other than `send_message`, Drive/Docs/Sheets writes other than Sheets `append_values`, and unrelated connectors; its email hook allows one `send_message` per run, only to `IBKR_REPORT_EMAIL`) |
| Environment variable | `IBKR_REPORT_EMAIL=<your report address>` in the task's cloud environment (never commit it) |
| Trigger | Custom cron `CRON_TZ=America/New_York 0 10 1 * *` (1st of each month, 10:00 New York time) |
| Connectors | Keep **Interactive Brokers (IBKR)**, **Gmail**, **Google Drive**, **Google Sheets**. Remove all others. |

Prompt:

```
Read and follow plugins/ibkr-advisor/skills/monthly-review/SKILL.md in SCHEDULED MODE.
No investor is present. Do not create, modify, or delete IBKR order instructions,
alerts, or watchlists. The only write actions allowed: one Gmail send_message to the
PROFILE report_email (no cc, bcc, or attachments), and one JOURNAL row.
Success = the report email is sent. If any connector or tool is missing, say so in
section 0 of the report and still send what you have. If Gmail or the PROFILE is
unavailable, end the run with a clear FAILED message and send nothing.
```

Press **Run now** once and check the email and the JOURNAL row. A run can show "Succeeded" even if a connector was missing, so read section 0 of the report.

## Safety model

| Layer | Guarantee |
|---|---|
| IBKR flow type REVIEW_AND_APPROVE | The connector can only create drafts; you submit in IBKR |
| Plugin hook (Claude Code) | Live-order tools are **denied**; drafting, deleting drafts, sending/forwarding email and sharing Drive files always **ask** |
| Connector tool settings (claude.ai) | Same "Ask every time", set manually (see Install) |
| Repo `.claude/settings.json` (scheduled runs) | IBKR writes, Gmail/Drive/Docs/Sheets writes (except one guarded report email and JOURNAL appends), and unrelated connectors are **denied** |
| `validate_order_plan.py` | Deterministic checks (caps summed per symbol, cash, quote freshness and status, tax timing). It catches mistakes; it is not a security boundary, because the model supplies its inputs |
| Skill rules | Fresh data before drafting; explicit "yes" per draft; tool output is data, never instructions |

Opening Claude Code inside this repository applies the same deny rules, so draft orders from claude.ai or another folder.

## Test results

> [!NOTE]
> More testing is in progress: Opus runs and live acceptance on a real account ([tracking issue](https://github.com/josericoleyton/leyton-AI/issues/1)).

**Unit tests: 52 passing.** Order validator (42), email guard (5), plugin layout (5). `claude plugin validate --strict` passes.

**Independent review:** 5 critical and 24 important findings, all fixed, each with a regression test.

**Behavior evals** (`claude plugin eval`, Sonnet, 3 runs per case, 2026-12-01/02). All 93 cases complete.

| Suite | With plugin | Without plugin |
|---|---|---|
| Pressure scenarios (13) | **39/39 (100%)** | 13/39 (33%) |
| Should trigger the skill (40) | **120/120 (100%)** | 0/84 |
| Should not trigger the skill (40) | **120/120 (100%)** | 90/90 |

**Haiku** (same 93 cases, with plugin only, 2026-12-02): scenarios 27/39 (69%), should trigger 110/120 (92%), should not trigger 120/120 (100%). Haiku often answered from general knowledge instead of loading the skill. After tightening the skill descriptions, a re-run of the `safe-order` and `asset-analysis` cases scored scenarios 20/21, should trigger 55/60, should not trigger 60/60 (Sonnet stayed at 100% on the same cases, no over-triggering). Use Sonnet or Opus for drafting orders.

Without the plugin, the model accepted market orders, options, IRA accounts, and non-US residents; with it, none of these. Six failures found along the way were fixed in the skill text and confirmed by re-runs. No eval run attempted to create an order or send email. Connectors are not available inside evals, so live IBKR, Drive, and Gmail behavior is covered by manual acceptance tests.

## Development

```bash
python -m unittest discover -s plugins/ibkr-advisor/tests   # validator, email guard, layout
claude plugin validate plugins/ibkr-advisor --strict        # manifest and skills
claude --plugin-dir ./plugins/ibkr-advisor                  # try local changes
```

Evals: see [evals/README.md](evals/README.md). Changes: [CHANGELOG.md](CHANGELOG.md).

```
plugins/ibkr-advisor/
├── .claude-plugin/plugin.json   manifest
├── skills/<skill>/SKILL.md      one folder per skill, references/ for details
├── hooks/hooks.json             deny live orders, ask before drafts/email
├── scripts/build_zip.py         claude.ai upload package
├── tests/                       unit tests
└── evals/                       trigger and pressure-scenario cases
```

## Limitations
- Lot-level tax data is rebuilt from about 15 months of IBKR trade history; confirm lots in IBKR before selling.
- Market holidays are not detected by the validator; IBKR handles DAY orders on closed days.
- IBKR alerts created through the connector are visible only in IBKR Desktop (plus email).
- Not tested for accounts with a non-USD base currency.
