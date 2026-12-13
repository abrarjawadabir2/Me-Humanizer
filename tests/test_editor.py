import importlib.util
from pathlib import Path
import unittest
spec = importlib.util.spec_from_file_location("editor", Path(__file__).parents[1] / "scripts/me_humanizer.py")
editor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(editor)
class EditorTests(unittest.TestCase):
    def test_check(self):
        text = "In order to prepare, read the report."
        self.assertEqual(editor.review(text)[0], text)
        self.assertEqual(editor.review(text)[1][0]["phrase"], "in order to")
    def test_protection(self):
        text = 'Keep  this.\n"Keep  this."\n```\ncode  here\n```\n'
        self.assertEqual(editor.review(text, True)[0], text.replace("Keep  this.", "Keep this.", 1))
    def test_idempotent(self):
        fixed = editor.review("Hello  world , today.  \n", True)[0]
        self.assertEqual(editor.review(fixed, True)[0], fixed)
        self.assertTrue(fixed.endswith("  \n"))
if __name__ == "__main__":
    unittest.main()
