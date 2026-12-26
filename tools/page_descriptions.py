"""Give each built page a search-oriented title and description.

Curated Ukrainian metadata for existing chapters, notebooks and topic hubs lives in
page_seo.json, English in page_seo.en.json. Apply it only to the HTML head (including social preview tags).
New pages without an entry retain the original first-paragraph fallback.

Zensical and MkDocs fall back to the book's site_description on pages that set none, so all
chapters share one snippet in search results. After the build, this script finds those shared
defaults (descriptions repeated on 5+ pages: one per language in a bilingual book) and replaces
them, page by page, with the page's own first real paragraph (about 155 characters, cut at a word).
Uncurated pages with their own `description:` front matter and the home pages keep theirs.
og:description and twitter:description get the same text when they repeat a default.

Usage:  python tools/page_descriptions.py site
"""

from __future__ import annotations

import html
import json
import re
import sys
from collections import Counter
from pathlib import Path
from html.parser import HTMLParser
from xml.etree import ElementTree as ET

LIMIT = 155
META = re.compile(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")([^"]*)(")')
DESC = re.compile(r'<meta name="description" content="([^"]*)"')
ARTICLE = re.compile(r'<article[^>]*>(.*?)</article>', re.S)
PARA = re.compile(r'<(p|blockquote|li)\b[^>]*>(.*?)</\1>', re.S)
SKIP = re.compile(r'colab\.research\.google\.com|Open In Colab|^\s*$')


def text_of(fragment: str) -> str:
    fragment = re.sub(r'<(script|style)\b.*?</\1>', ' ', fragment, flags=re.S)
    fragment = re.sub(r'<[^>]+>', ' ', fragment)
    text = re.sub(r'\s+', ' ', html.unescape(fragment)).strip()
    return re.sub(r'\s+([,.;:!?…)])', r'\1', text).replace('( ', '(')


def shorten(text: str) -> str:
    if len(text) <= LIMIT:
        return text
    cut = text[: LIMIT - 1]
    cut = cut[: cut.rfind(' ')] if ' ' in cut else cut
    return cut.rstrip(' ,;:—-') + '…'


def first_paragraph(page: str) -> str | None:
    match = ARTICLE.search(page)
    body = match.group(1) if match else page
    parts: list[str] = []
    for _, inner in PARA.findall(body):  # a short lead-in ("…:") is joined with what follows
        if SKIP.search(inner):
            continue
        text = text_of(inner)
        if len(text) < 20 and not parts:
            continue
        parts.append(text)
        if sum(map(len, parts)) >= 110:
            break
    return shorten(' '.join(parts)) if parts and sum(map(len, parts)) >= 40 else None



HEAD = re.compile(r"(<head\b[^>]*>)(.*?)(</head\s*>)", re.I | re.S)
TITLE = re.compile(r"<title\b[^>]*>.*?</title\s*>", re.I | re.S)
META_TAG = re.compile(r"<meta\b[^>]*>", re.I)
MANIFEST = Path(__file__).with_name("page_seo.json")
MANIFEST_EN = Path(__file__).with_name("page_seo.en.json")
SITE_URL = "https://nikoriak.dev/data-science-visualization/"
SM = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


class MetaAttrs(HTMLParser):
    def __init__(self, markup: str):
        super().__init__(convert_charrefs=True)
        self.attrs = {}
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        if tag == "meta":
            self.attrs = dict(attrs)


def rewrite_head(page: str, title: str, description: str) -> str:
    match = HEAD.search(page)
    if not match:
        raise ValueError("Page has no HTML head")
    head = match.group(2)
    title_html = html.escape(title, quote=False)
    head, count = TITLE.subn(lambda _: f"<title>{title_html}</title>", head)
    if count != 1:
        raise ValueError(f"Expected one HTML title, found {count}")
    replacements = {
        "description": description,
        "og:description": description,
        "twitter:description": description,
        "og:title": title,
        "twitter:title": title,
    }
    seen = set()

    def meta(tag):
        a = MetaAttrs(tag.group()).attrs
        attr = "name" if "name" in a else "property"
        key = a.get(attr)
        if key not in replacements:
            return tag.group()
        if key in seen:
            raise ValueError(f"Duplicate head meta tag: {key}")
        seen.add(key)
        return f'<meta {attr}="{key}" content="{html.escape(replacements[key], quote=True)}">'

    head = META_TAG.sub(meta, head)
    if seen != replacements.keys():
        raise ValueError(f"Missing SEO meta tags: {sorted(replacements.keys() - seen)}")
    return page[:match.start(2)] + head + page[match.end(2):]


def apply_curated(site: Path, manifest: dict, base: str = SITE_URL) -> set[Path]:
    sitemap = ET.parse(site / "sitemap.xml").getroot()
    if sitemap.tag != SM + "urlset":
        raise ValueError("Expected URL set in sitemap.xml")
    urls = {node.text for node in sitemap.iter(SM + "loc")}
    titles, descriptions, curated = set(), set(), set()
    for route, metadata in manifest.items():
        if route and (route.startswith("/") or not route.endswith("/") or ".." in route.split("/")):
            raise ValueError(f"Invalid route in page_seo.json: {route}")
        title, description = metadata["title"], metadata["description"]
        if not title.strip() or not description.strip() or len(description) > LIMIT:
            raise ValueError(f"Invalid title or description for {route}")
        if title in titles or description in descriptions:
            raise ValueError(f"Repeated curated metadata for {route}")
        titles.add(title)
        descriptions.add(description)
        if base + route not in urls:
            raise ValueError(f"Curated route missing from sitemap: {route}")
        path = site / route / "index.html"
        if not path.is_file():
            raise ValueError(f"Curated route has no HTML: {route}")
        page = path.read_text(encoding="utf-8")
        try:
            new = rewrite_head(page, title, description)
        except ValueError as exc:
            raise ValueError(f"{route}: {exc}") from exc
        if page != new:
            path.write_text(new, encoding="utf-8")
        curated.add(path)
    print(f"page_descriptions: applied curated SEO to {len(curated)} pages")
    return curated


def main(site: Path) -> None:
    curated = apply_curated(site, json.loads(MANIFEST.read_text(encoding="utf-8")))
    if (site / "en").is_dir() and MANIFEST_EN.is_file():
        curated |= apply_curated(site / "en", json.loads(MANIFEST_EN.read_text(encoding="utf-8")), SITE_URL + "en/")
    pages = [p for p in site.rglob('*.html') if p.name != '404.html']
    found = {p: DESC.search(p.read_text(encoding='utf-8')) for p in pages}
    counts = Counter(m.group(1) for m in found.values() if m)
    if not counts:
        print('page_descriptions: no meta descriptions found')
        return
    defaults = {text for text, n in counts.items() if n >= 5}
    homes = {site / 'index.html'} | {p for p in site.glob('*/index.html') if p.parent.name in {'en', 'uk'}}
    changed = 0
    for page_path, match in found.items():
        if page_path in curated or not match or match.group(1) not in defaults or page_path in homes:
            continue
        page = page_path.read_text(encoding='utf-8')
        own = first_paragraph(page)
        if not own:
            continue
        value = html.escape(own, quote=True)
        new = META.sub(lambda m: m.group(1) + value + m.group(3) if m.group(2) in defaults else m.group(0), page)
        if new != page:
            page_path.write_text(new, encoding='utf-8')
            changed += 1
    print(f'page_descriptions: {changed} of {len(pages)} pages got their own description')


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv) > 1 else 'site'))

