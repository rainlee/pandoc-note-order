import io
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from note_order import main, outline


class BookTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ch = self.root / "chapters"
        self.ch.mkdir()
        for title in ("Intro A", "Build"):
            (self.ch / (title + ".md")).write_text("# Heading", encoding="utf-8")
        self.index = self.root / "Order.md"
        self.write("\ufeff![[chapters/Intro A]]\n\n![[chapters/Build]]")

    def write(self, text):
        self.index.write_text(text, encoding="utf-8")

    def test_order(self):
        self.assertEqual(outline(self.root), ["chapters/Intro A.md", "chapters/Build.md"])

    def test_omitted_missing_repeated(self):
        self.write("![[chapters/Build]]\n![[chapters/Build]]\n![[chapters/Lost]]")
        err, out = io.StringIO(), io.StringIO()
        with patch("note_order.Path.cwd", return_value=self.root), redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(main(), 1)
        self.assertEqual(out.getvalue(), "")
        for part in ("Unlisted chapter", ":2 repeated", ":3 missing"):
            self.assertIn(part, err.getvalue())

    def test_invalid(self):
        for text in ("![[chapters/../Secret]]", "![[chapters/Build#Part]]",
                     "[[Build]]", "![[chapters/Build|Alias]]"):
            self.write(text)
            with self.assertRaisesRegex(ValueError, "expected"):
                outline(self.root)

    def test_empty(self):
        (self.ch / "Build.md").write_text("   ")
        with self.assertRaisesRegex(ValueError, "Empty"):
            outline(self.root)

    def test_link(self):
        try:
            (self.ch / "Other.md").symlink_to(self.index)
        except OSError:
            self.skipTest("File links unavailable")
        with self.assertRaisesRegex(ValueError, "No links"):
            outline(self.root)
