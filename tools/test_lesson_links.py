"""Check the round trip from the book to Colab and back after a lesson split."""

import json
import unittest
from pathlib import Path


class LessonLinkTests(unittest.TestCase):
    def test_colab_and_book_links_keep_the_lesson_and_language(self):
        docs = Path(__file__).resolve().parents[1] / "docs"
        site = "https://nikoriak.dev/data-science-visualization/"
        colab = "https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/"
        for path in docs.glob("*.ipynb"):
            with self.subTest(lesson=path.name):
                cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
                header = "".join(cells[0]["source"])
                footer = "".join(cells[-1]["source"])
                language = "en/" if path.stem.endswith(".en") else ""
                url = site + language + path.stem.removesuffix(".en") + "/"
                self.assertIn(colab + path.name, header)
                self.assertIn(url, header)
                if "📖" in footer:
                    self.assertIn(url, footer)
