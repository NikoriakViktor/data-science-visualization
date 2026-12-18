"""MkDocs hook: fix relative links that MkDocs itself does not rewrite.

mkdocs-jupyter copies markdown from notebooks as is, and the standalone HTML pages in
docs/interactive/ are copied without processing. Their links point to source files
(`01_big_o.ipynb`, `../05_oop/patterns/x.md`). On the site those pages live at
directory URLs (`01_big_o/`), so the hook rewrites:

* `*.ipynb` / `*.md` inside docs/  → the page URL (relative to the current page);
* other files inside docs/ (html, images) → their path relative to the page URL;
* anything outside docs/ (`../../projects/...`) → the file on GitHub.
"""
import posixpath
import re
from pathlib import Path

LINK = re.compile(r'(href|src)="([^"#?:]+?)(#[^"]*)?"')
MARK = "<!-- postbuild_links -->"  # same marker as tools/postbuild_links.py: it skips pages done here
_cfg = {}


def on_config(config):
    _cfg["docs"] = Path(config["docs_dir"])
    repo = (config.get("repo_url") or "").rstrip("/")
    _cfg["blob"] = repo + "/blob/main/"
    _cfg["tree"] = repo + "/tree/main/"
    return config


def _page_url(src: str) -> str:
    """docs-relative source path → site directory URL (use_directory_urls)."""
    stem = src.rsplit(".", 1)[0]
    if stem == "index" or stem.endswith("/index"):
        stem = stem[: -len("index")].rstrip("/")
        return stem + "/" if stem else ""
    return stem + "/"


def _rewrite(html: str, src_dir: str, base_url: str) -> str:
    docs = _cfg["docs"]

    def sub(m):
        attr, target, frag = m.group(1), m.group(2), m.group(3) or ""
        if target.startswith(("/", "data")) or "${" in target:
            return m.group(0)
        resolved = posixpath.normpath(posixpath.join(src_dir, target))
        if resolved.startswith("../"):  # outside docs/ → GitHub
            repo_path = resolved[3:]
            if repo_path.startswith("../"):
                return m.group(0)
            full = docs.parent / repo_path
            kind = "tree" if full.is_dir() or target.endswith("/") else "blob"
            return f'{attr}="{_cfg[kind]}{repo_path}{frag}"'
        if resolved.endswith((".ipynb", ".md")) and (docs / resolved).exists():
            url = _page_url(resolved)
            rel = posixpath.relpath(url or ".", base_url or ".")
            rel = "./" if rel == "." else rel + ("/" if url.endswith("/") and not rel.endswith("/") else "")
            return f'{attr}="{rel}{frag}"'
        if (docs / resolved).is_file():  # other files in docs/ (html, images)
            return f'{attr}="{posixpath.relpath(resolved, base_url or ".")}{frag}"'
        return m.group(0)

    return LINK.sub(sub, html)


def on_post_page(output, page, config):
    src = page.file.src_uri
    if not src.endswith(".ipynb"):
        return output
    # only the article body: theme links (assets/, search/) are already page-relative
    start = output.find("<article")
    end = output.rfind("</article>")
    if start < 0 or end < 0:
        return output
    body = _rewrite(output[start:end], posixpath.dirname(src), page.url.rstrip("/"))
    return output[:start] + body + output[end:] + MARK + "\n"


def on_post_build(config):
    site, docs = Path(config["site_dir"]), _cfg["docs"]
    for p in docs.rglob("*.html"):
        rel = p.relative_to(docs).as_posix()
        out = site / rel
        if out.exists():
            d = posixpath.dirname(rel)
            html = out.read_text(encoding="utf-8")
            if MARK not in html:
                out.write_text(_rewrite(html, d, d) + MARK + "\n", encoding="utf-8")
