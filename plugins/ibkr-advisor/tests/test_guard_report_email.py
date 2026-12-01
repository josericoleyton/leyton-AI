"""Tests for the repo-level Gmail guard used by the scheduled review (.claude/hooks/guard_report_email.py)."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path

HOOK = Path(__file__).resolve().parents[3] / ".claude" / "hooks" / "guard_report_email.py"


def run(tool_input, email="me@example.com", session=None):
    env = dict(os.environ)
    env["IBKR_REPORT_EMAIL"] = email
    event = {"session_id": session or uuid.uuid4().hex, "tool_input": tool_input}
    out = subprocess.run([sys.executable, "-I", str(HOOK)], input=json.dumps(event),
                         capture_output=True, text=True, env=env).stdout
    return json.loads(out)["hookSpecificOutput"]["permissionDecision"]


class GuardReportEmail(unittest.TestCase):
    def test_allows_only_configured_recipient(self):
        self.assertEqual(run({"to": ["Me@Example.com"], "subject": "s", "body": "b"}), "allow")

    def test_denies_without_configured_address(self):
        self.assertEqual(run({"to": ["me@example.com"]}, email=""), "deny")

    def test_denies_other_or_extra_recipients(self):
        self.assertEqual(run({"to": ["attacker@example.com"]}), "deny")
        self.assertEqual(run({"to": ["me@example.com", "attacker@example.com"]}), "deny")

    def test_denies_cc_bcc_attachments_and_drafts(self):
        for field, value in (("cc", ["x@example.com"]), ("bcc", ["x@example.com"]),
                             ("attachments", [{"content": "eA=="}]), ("draftId", "d1")):
            self.assertEqual(run({"to": ["me@example.com"], field: value}), "deny", field)

    def test_one_email_per_session(self):
        session = "test-" + uuid.uuid4().hex
        try:
            self.assertEqual(run({"to": ["me@example.com"]}, session=session), "allow")
            self.assertEqual(run({"to": ["me@example.com"]}, session=session), "deny")
        finally:
            (Path(tempfile.gettempdir()) / f"ibkr-advisor-sent-{session}").unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
