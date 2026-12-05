"""The documented CLI and the real CLI must not drift (T108)."""
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "scripts" / "pptx_tools.py"

EXPECTED = {
    "look", "watch", "glance", "compare", "shell", "fit", "arrange", "seen",
    "motion", "inventory", "sample", "scale", "numbers", "extract", "check",
    "retable", "cutout", "rechart", "unstretch", "components", "ungroup",
    "component", "place",
}


def cli_names():
    out = subprocess.run(
        [sys.executable, str(TOOL), "--help"],
        capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout
    match = re.search(r"\{([a-z0-9_,]+)\}", out)
    if not match:
        raise AssertionError("could not read the subcommand list from --help")
    return {name.strip() for name in match.group(1).split(",") if name.strip()}


class CliDocs(unittest.TestCase):
    def test_help_lists_the_expected_commands(self):
        self.assertEqual(cli_names(), EXPECTED)

    def test_every_command_is_documented_in_the_cli_reference(self):
        text = (ROOT / "docs" / "CLI.md").read_text(encoding="utf-8")
        missing = sorted(name for name in EXPECTED if not re.search(rf"`{name}\b", text))
        self.assertEqual(missing, [], f"docs/CLI.md does not document: {missing}")

    def test_cli_reference_lists_each_command_once(self):
        text = (ROOT / "docs" / "CLI.md").read_text(encoding="utf-8")
        names = [m.group(1) for m in re.finditer(r"(?m)^\|\s*`([a-z][a-z-]*)\b", text)]
        self.assertEqual(len(names), len(set(names)), f"duplicate command rows: {names}")
        self.assertEqual(set(names), EXPECTED)

    def test_no_fake_command_in_the_entry_points(self):
        names = cli_names()
        for rel in ("README.md", "skills/pptx/SKILL.md", "skills/pptx/CARD.md"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            for match in re.finditer(r"pptx_tools\.py\s+([a-z]+)", text):
                self.assertIn(match.group(1), names, f"{rel} names a command that does not exist")

    def test_entry_points_point_at_the_cli_reference(self):
        for rel in ("README.md", "skills/pptx/SKILL.md"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("docs/CLI.md", text, rel)


if __name__ == "__main__":
    unittest.main()
