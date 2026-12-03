# Changelog

## 0.1.4 (2026-12-03)

- `setup-advisor` numbers every question Q1, Q2... in the order asked, starting with eligibility; one round per message.

## 0.1.3 (2026-12-03)

- All skills: shorter replies. No printed checklist, step names, or passing checks; only questions, results, previews, and problems.

## 0.1.2 (2026-12-03)

- `setup-advisor` asks in rounds: questions numbered Q1-Q15 across the setup, choices as plain bullets, and a recommended answer that "yes" accepts.
- `setup-advisor` no longer declines to propose allocations; it presents the model portfolios and the investor decides.
- Eligibility handles dual tax residents.

## 0.1.1 (2026-12-03)

- Plugin icon.
- Clearer skill triggers (Haiku now loads `safe-order` and `asset-analysis` reliably).
- `setup-advisor` names out-of-scope instruments even when a connector is missing; `safe-order` states a missing IBKR connector.
- Evals complete on Sonnet, Haiku, and Opus.

## 0.1.0 (2026-12-01)

First beta.

- Skills: `setup-advisor`, `monthly-review`, `asset-analysis`, `safe-order`.
- Deterministic order-plan validator with 42 unit tests.
- Plugin hooks: deny live-order tools; ask before drafts, draft deletion, outbound email, and Drive sharing.
- Repository lockdown and email guard for the scheduled monthly review.
- Eval suite: 80 trigger cases and 13 pressure scenarios.
