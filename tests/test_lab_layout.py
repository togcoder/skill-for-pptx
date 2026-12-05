"""The lab layout rules (lab/standards/OUTPUTS.md) hold for the repository."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"lab"/"tools"))
import check_layout  # noqa: E402


class LabLayoutTests(unittest.TestCase):
    def test_repository_layout(self):
        self.assertEqual(check_layout.problems(),[])

    def test_root_allowlist_still_rejects_stray_files(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"README.md").write_text("allowed",encoding="utf-8")
            (root/"stray.txt").write_text("no",encoding="utf-8")
            (root/"deck.pptx").write_bytes(b"no")
            problems=check_layout._root_problems(root)
            self.assertTrue(any("stray.txt" in p for p in problems),problems)
            self.assertTrue(any("deck.pptx" in p for p in problems),problems)

    def test_every_domain_has_a_card(self):
        for d in (ROOT/"domains").iterdir():
            if d.is_dir() and not d.name.startswith("_"):
                self.assertTrue((d/"DOMAIN.md").is_file(),d.name)


if __name__=="__main__":
    unittest.main()
