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
    def test_reference_links_preserve_labels_and_identifiers(self):
        for link, key in (("[In order to appeal][Rule , 4]", "Rule , 4"),
                          ("[In order to appeal , part 1][]", "In order to appeal , part 1")):
            with self.subTest(link=link):
                text = f"Please  read {link} first.\n[{key}]: /appeals\n"
                self.assertEqual(editor.review(text), (text, []))
                self.assertEqual(editor.review(text, True), (text.replace("Please  read", "Please read"), []))

    def test_prose_around_reference_links(self):
        text = "In order to apply, see [the  form][a] and [the  guide][b] today , please."
        fixed, findings = editor.review(text, True)
        self.assertEqual(fixed, text.replace("today ,", "today,"))
        self.assertEqual([f["phrase"] for f in findings], ["in order to"])

    def test_idempotent(self):
        fixed = editor.review("Hello  world , today.  \n", True)[0]
        self.assertEqual(editor.review(fixed, True)[0], fixed)
        self.assertTrue(fixed.endswith("  \n"))

    def test_apostrophes_in_prose(self):
        phrase = "in today's fast-paced world"
        for mark in ("'", "’"):
            text = f"In today{mark}s fast-paced world, the office opens at nine."
            result, findings = editor.review(text)
            self.assertEqual(result, text)
            self.assertEqual([f["phrase"] for f in findings], [phrase])
            self.assertIsNone(findings[0]["suggestion"])
            self.assertEqual(editor.review(text, True)[0], text)

    def test_apostrophes_inside_quotations(self):
        for quote in ("'Don't  leave in order to help.'", "‘Don’t  leave in order to help.’"):
            text = f"He  wrote {quote}  Then  he left."
            self.assertEqual(editor.review(text, True), (f"He wrote {quote}  Then he left.", []))
            findings = editor.review(quote + " In order to go.")[1]
            self.assertEqual([f["phrase"] for f in findings], ["in order to"])
if __name__ == "__main__":
    unittest.main()
