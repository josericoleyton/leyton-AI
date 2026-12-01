"""Structural checks: shared reference copies stay identical; hook commands emit valid decisions."""

import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
ALLOWED_FRONTMATTER = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}


class Layout(unittest.TestCase):
    def test_profile_access_copies_identical(self):
        copies = sorted(SKILLS.glob("*/references/profile-access.md"))
        self.assertEqual(len(copies), 3)
        texts = {c.read_text(encoding="utf-8") for c in copies}
        self.assertEqual(len(texts), 1, [str(c) for c in copies])

    def test_frontmatter_is_claude_ai_portable(self):
        for skill in SKILLS.glob("*/SKILL.md"):
            text = skill.read_text(encoding="utf-8")
            front = text.split("---")[1]
            keys = {line.split(":")[0].strip() for line in front.strip().splitlines() if ":" in line}
            self.assertLessEqual(keys, ALLOWED_FRONTMATTER, skill)
            name = re.search(r"^name:\s*(\S+)", front, re.M).group(1)
            self.assertEqual(name, skill.parent.name)
            desc = re.search(r"^description:\s*(.+)$", front, re.M).group(1)
            self.assertLessEqual(len(desc), 1024, skill)
            self.assertLess(len(text.splitlines()), 500, skill)

    def test_relative_links_resolve(self):
        for md in ROOT.rglob("*.md"):
            if "dist" in md.parts:
                continue
            for target in re.findall(r"\]\(([^)#:]+)\)", md.read_text(encoding="utf-8")):
                self.assertTrue((md.parent / target).exists(), f"{md}: {target}")

    def test_hook_commands_emit_valid_decisions(self):
        hooks = json.loads((ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        decisions = []
        for entry in hooks["hooks"]["PreToolUse"]:
            re.compile(entry["matcher"])
            for h in entry["hooks"]:
                out = subprocess.run(["bash", "-c", h["command"]], capture_output=True, text=True).stdout
                decisions.append(json.loads(out)["hookSpecificOutput"]["permissionDecision"])
        self.assertEqual(decisions, ["deny", "ask"])

    def test_hook_matchers_cover_dangerous_tools(self):
        hooks = json.loads((ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
        deny, ask = re.compile(hooks[0]["matcher"]), re.compile(hooks[1]["matcher"])
        ib = "mcp__claude_ai_Interactive_Brokers_IBKR__"
        for tool in ("submit_order", "modify_order", "cancel_order"):
            self.assertTrue(deny.fullmatch(ib + tool), tool)
        for tool in (ib + "create_order_instruction", ib + "delete_order_instruction",
                     "mcp__claude_ai_Gmail__send_message", "mcp__claude_ai_Gmail__forward",
                     "mcp__claude_ai_Google_Drive__share_file"):
            self.assertTrue(ask.fullmatch(tool), tool)
        self.assertIsNone(ask.fullmatch(ib + "get_account_summary"))


if __name__ == "__main__":
    unittest.main()
