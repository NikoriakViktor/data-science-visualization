"""Regression tests for curated SEO metadata shared by both site builders."""

import json
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from language_seo import EN_SOURCES, SERVICE
from page_descriptions import MANIFEST, MANIFEST_EN, SITE_URL, SM, apply_curated, rewrite_head

SAMPLE = '''<!doctype html><html lang="uk"><head>
<title>Old story title</title>
<meta name="description" content="Old">
<meta content="Old" property="og:title" />
<meta property="og:description" content="Old">
<meta name="twitter:title" content="Old">
<meta name="twitter:description" content="Old">
<link rel="canonical" href="https://nikoriak.dev/data-science-visualization/">
</head><body><article><h1>Історія Анни</h1><p>Текст книги.</p>
<svg><title>Keep this title</title></svg></article></body></html>'''


class SEOMetadataTests(unittest.TestCase):
    def test_only_head_changes_and_metadata_is_escaped(self):
        title = "Pandas & DuckDB"
        description = 'Практика "Pandas" та DuckDB'
        result = rewrite_head(SAMPLE, title, description)
        self.assertIn("<title>Pandas &amp; DuckDB</title>", result)
        self.assertEqual(result.count('Практика &quot;Pandas&quot; та DuckDB'), 3)
        self.assertIn('content="Pandas &amp; DuckDB"', result)
        self.assertEqual(result.split("</head>")[1], SAMPLE.split("</head>")[1])
        self.assertIn('<link rel="canonical" href="https://nikoriak.dev/data-science-visualization/">', result)
        self.assertEqual(rewrite_head(result, title, description), result)

    def test_missing_metadata_tag_is_error(self):
        with self.assertRaisesRegex(ValueError, "Missing SEO meta tags"):
            rewrite_head(SAMPLE.replace('<meta name="twitter:title" content="Old">', ''), "Title", "Description")

    def fixture(self, site, routes, base=SITE_URL):
        sitemap = ET.Element(SM + "urlset")
        for route in routes:
            page = site / route / "index.html"
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text(SAMPLE, encoding="utf-8")
            entry = ET.SubElement(sitemap, SM + "url")
            ET.SubElement(entry, SM + "loc").text = base + route
        ET.ElementTree(sitemap).write(site / "sitemap.xml", encoding="utf-8")

    def test_metadata_covers_every_published_source_in_its_language(self):
        docs = MANIFEST.parent.parent / "docs"
        routes = {MANIFEST: set(), MANIFEST_EN: set()}
        for path in docs.rglob("*"):
            if path.suffix not in {".md", ".ipynb"} or ".ipynb_checkpoints" in path.parts:
                continue
            if SERVICE.match(path.relative_to(docs).as_posix()):
                continue
            english = path.name.endswith(EN_SOURCES)
            stem = path.stem.removesuffix(".en")
            route = path.parent.relative_to(docs)
            if stem.lower() not in {"index", "readme"}:
                route /= stem
            routes[MANIFEST_EN if english else MANIFEST].add(
                route.as_posix() + "/" if route.parts else ""
            )
        for manifest, expected in routes.items():
            with self.subTest(manifest=manifest.name):
                self.assertSetEqual(set(json.loads(manifest.read_text(encoding="utf-8"))), expected)

    def test_real_data_lessons_have_bilingual_routes_and_navigation(self):
        root = MANIFEST.parent.parent
        routes = {
            page.stem + "/" for page in (root / "docs").glob("04_real_*.ipynb")
            if not page.name.endswith(".en.ipynb")
        }
        self.assertEqual(len(routes), 10)
        self.assertIn("04_real_datasets/", routes)
        menu = (root / "mkdocs.yml").read_text(encoding="utf-8").split("nav:", 1)[1]
        for manifest in (MANIFEST, MANIFEST_EN):
            metadata = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual({r for r in metadata if r.startswith("04_real_")}, routes)
        for route in routes:
            filename = route.rstrip("/") + ".ipynb"
            self.assertEqual(sum(line.endswith(": " + filename) for line in menu.splitlines()), 1, route)

    def test_manifest_unique_and_applies_to_all_declared_routes(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            self.fixture(site, manifest)
            curated = apply_curated(site, manifest)
            self.assertEqual(len(curated), len(manifest))
            for route, meta in manifest.items():
                page = site / route / "index.html"
                self.assertIn("<title>", page.read_text(encoding="utf-8"))
                self.assertIn("Історія Анни", page.read_text(encoding="utf-8"))

    def test_english_manifest_applies_under_en(self):
        manifest = json.loads(MANIFEST_EN.read_text(encoding="utf-8"))
        self.assertLessEqual(set(manifest), set(json.loads(MANIFEST.read_text(encoding="utf-8"))))
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            self.fixture(site, manifest, SITE_URL + "en/")
            self.assertEqual(len(apply_curated(site, manifest, SITE_URL + "en/")), len(manifest))

    def test_seaborn_plotly_routes(self):
        root = MANIFEST.parent.parent
        docs = root / "docs"
        nav = (root / "mkdocs.yml").read_text(encoding="utf-8")
        routes = {p.stem + "/" for p in docs.glob("03_*.ipynb") if not p.stem.endswith(".en")}
        self.assertEqual(len(routes), 7)
        self.assertIn("03_seaborn_plotly/", routes)
        for route in routes:
            stem = route.rstrip("/")
            self.assertTrue((docs / (stem + ".en.ipynb")).exists())
            self.assertEqual(nav.count(": " + stem + ".ipynb"), 1)
        for manifest in (MANIFEST, MANIFEST_EN):
            pages = json.loads(manifest.read_text(encoding="utf-8"))
            for field in ("title", "description"):
                self.assertEqual(len({pages[r][field] for r in routes}), len(routes))

    def test_dashboard_steps_have_paired_pages_and_unique_metadata(self):
        root = MANIFEST.parent.parent
        nav = (root / "mkdocs.yml").read_text(encoding="utf-8")
        for slug, count in (("streamlit", 13), ("dash", 12)):
            pages = [p for p in (root / "docs/dashboards").glob(slug + "*.md")
                     if not p.name.endswith(".en.md")]
            self.assertEqual(len(pages), count)
            for step, page in enumerate(sorted(pages), 1):
                self.assertEqual(nav.count(": dashboards/" + page.name), 1)
                for source in (page, page.with_suffix(".en.md")):
                    self.assertIn("{ #step-%d }" % step, source.read_text(encoding="utf-8"))
            for manifest in (MANIFEST, MANIFEST_EN):
                entries = json.loads(manifest.read_text(encoding="utf-8"))
                for field in ("title", "description"):
                    values = {entries["dashboards/" + p.stem + "/"][field] for p in pages}
                    self.assertEqual(len(values), count)

    def test_final_lessons_link_to_the_next_topic_in_both_languages(self):
        root = MANIFEST.parent.parent
        steps = ["06_ethics", "06b_export", "07_briefing", "07b_research",
                 "08_capstone", "08a_defence", "08b_budget", "epilogue"]
        menu = (root / "mkdocs.yml").read_text(encoding="utf-8")
        for suffix, manifest in (("", MANIFEST), (".en", MANIFEST_EN)):
            entries = json.loads(manifest.read_text(encoding="utf-8"))
            for current, following in zip(steps, steps[1:]):
                with self.subTest(lesson=current, language=suffix):
                    self.assertIn(current + "/", entries)
                    self.assertIn(": " + current + ".ipynb", menu)
                    path = root / "docs" / f"{current}{suffix}.ipynb"
                    cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
                    self.assertIn("docs/" + path.name, "".join(cells[0]["source"]))
                    self.assertIn("/" + following + "/", "".join(cells[-1]["source"]))

    def test_statistics_lesson_order_and_metadata(self):
        root = MANIFEST.parent.parent
        menu = (root / "mkdocs.yml").read_text(encoding="utf-8")
        lessons = [line.split(": ")[-1] for line in menu.splitlines()
                   if line.endswith(".ipynb") and ": 01" in line
                   and ": 01_" not in line]
        self.assertEqual(len(set(lessons)), 15)
        self.assertEqual(lessons[:2], ["01a_statistics.ipynb", "01a_markets.ipynb"])
        for suffix, manifest in (("", MANIFEST), (".en", MANIFEST_EN)):
            entries = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertIn("statistics_guide/", entries)
            guide = (root / "docs" / f"statistics_guide{suffix}.md").read_text(encoding="utf-8")
            for n, filename in enumerate(lessons, 1):
                stem = Path(filename).stem
                self.assertIn(stem + "/", entries)
                self.assertIn(f"]({filename})", guide)
                page = root / "docs" / f"{stem}{suffix}.ipynb"
                header = "".join(json.loads(page.read_text(encoding="utf-8"))["cells"][0]["source"])
                self.assertIn(f" · {n} · ", header)
                self.assertIn("statistics_guide/", header)

    def test_matplotlib_lesson_routes(self):
        root = MANIFEST.parent.parent
        menu = (root / "mkdocs.yml").read_text(encoding="utf-8")
        lessons = sorted((root / "docs").glob("02_matplotlib*.ipynb"))
        stems = {p.stem for p in lessons if not p.name.endswith(".en.ipynb")}
        self.assertEqual(len(stems), 10)
        self.assertEqual(stems, {p.stem.removesuffix(".en") for p in lessons if p.name.endswith(".en.ipynb")})
        for stem in stems:
            self.assertIn(f": {stem}.ipynb", menu)
        for manifest in (MANIFEST, MANIFEST_EN):
            pages = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual(len({pages[stem + "/"]["title"] for stem in stems}), 10)

    def test_stale_route_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            self.fixture(site, [""])
            with self.assertRaisesRegex(ValueError, "missing from sitemap"):
                apply_curated(site, {"not-a-chapter/": {"title": "Title", "description": "Description"}})

    def test_duplicate_descriptions_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            self.fixture(site, ["", "chapter/"])
            with self.assertRaisesRegex(ValueError, "Repeated curated metadata"):
                apply_curated(site, {
                    "": {"title": "Title 1", "description": "Same description"},
                    "chapter/": {"title": "Title 2", "description": "Same description"},
                })


if __name__ == "__main__":
    unittest.main()
