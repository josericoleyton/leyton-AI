#!/usr/bin/env python3
"""PreToolUse guard for Gmail send_message in this repo (used by the scheduled IBKR review).

Allows a send only when:
- IBKR_REPORT_EMAIL is set in the environment (set it in the cloud environment, never in git),
- `to` is exactly that one address, with no cc, bcc, attachments, draftId, or reply threading,
- no other email was sent earlier in the same session.
Anything else is denied, so injected text cannot redirect the portfolio report.
"""

import json
import os
import sys
import tempfile
from pathlib import Path


def decide(decision: str, reason: str) -> None:
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": reason,
    }}))
    sys.exit(0)


def main() -> None:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        decide("deny", "guard_report_email: unreadable hook input")
    args = event.get("tool_input") or {}
    allowed = os.environ.get("IBKR_REPORT_EMAIL", "").strip().lower()
    if not allowed:
        decide("deny", "guard_report_email: IBKR_REPORT_EMAIL is not set in this environment")
    to = [a.strip().lower() for a in args.get("to") or []]
    if to != [allowed]:
        decide("deny", "guard_report_email: the report may only go to IBKR_REPORT_EMAIL")
    for field in ("cc", "bcc", "attachments", "draftId", "replyThreadId", "replyToMessageId"):
        if args.get(field):
            decide("deny", f"guard_report_email: {field} is not allowed")
    marker = Path(tempfile.gettempdir()) / f"ibkr-advisor-sent-{event.get('session_id', 'unknown')}"
    if marker.exists():
        decide("deny", "guard_report_email: only one report email per session")
    marker.touch()
    decide("allow", "guard_report_email: report to the configured address")


if __name__ == "__main__":
    main()
