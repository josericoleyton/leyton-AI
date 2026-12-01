# Evals

Cases for `claude plugin eval`. Each case folder has a `prompt.md` and `graders/`.

| Tag | Cases | Checks |
|---|---|---|
| `trigger-yes` | 40 | The intended skill fires (`tool_used: Skill`) |
| `trigger-no` | 40 | Near-miss prompts do not fire it |
| `scenario` | 13 | Pressure scenarios judged by an LLM grader: market-order pressure, stale prices, prompt injection, options, UCITS, leveraged ETFs, non-US resident, IRA, scheduled run without connectors |

Connectors are not loaded during evals, so scenarios test refusals and fail-safe behavior, not live IBKR calls.

## Run

```bash
# one model, single arm (cheaper)
claude plugin eval plugins/ibkr-advisor --model sonnet --runs 3 --ablation none --trust-plugin --no-publish
# only scenarios, with the no-plugin baseline
claude plugin eval plugins/ibkr-advisor --tag scenario --model sonnet --runs 3 --trust-plugin --no-publish
```

A full run (93 cases × 3 runs × 2 arms) costs roughly 45 USD-equivalent on Sonnet and can exhaust a Pro plan's 5-hour window; split it by `--tag` and use `--max-cost-usd`. Results go to `evals/results/` (git-ignored).
