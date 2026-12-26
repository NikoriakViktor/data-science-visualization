"""Post-build step: fix relative links that the site generator does not rewrite.

Usage: tools/build_site.py calls fix_links() for each language. After a MkDocs build, from the repo root:
    python3 tools/postbuild_links.py [site]
* notebook pages: the Colab-only lines «📖 Відкрити … у книзі» / «Повернутися до …» are removed (see COLAB_ONLY).

Zensical does not run MkDocs hooks, so this script does the job of the MkDocs hook
`tools/mkdocs_hooks/notebook_links.py` on the finished `site/`. After a MkDocs build (the
fallback builder) the hook has already done it and marked the pages, so the script changes
nothing; without the hook it would handle a MkDocs build too (it reads the `generator` meta tag).

Links in the book's sources point to source files (`01_big_o.ipynb`, `../05_oop/patterns/x.md`,
`../../projects/dispatch/`). On the site pages live at directory URLs (`01_big_o/`), so:

* `*.ipynb` / `*.md` inside docs/  → the page URL (relative to the current page);
* other files inside docs/ (html, images) → their path relative to the page URL;
* anything outside docs/ (`../../projects/...`) → the file on GitHub.

Where the generator left links as they are in the source:
* standalone HTML pages in docs/ (docs/interactive/ …) — copied as is by both generators;
* notebook pages built by MkDocs (mkdocs-jupyter) — the article body;
* notebook pages built by Zensical — only the headings copied into the page's table of
  contents (Zensical keeps a heading's links there as raw HTML).
Zensical itself rewrites the links in a notebook's body to page-relative URLs, except that a
link outside docs/ becomes `../../../projects/x/`, which points nowhere: those go to GitHub.

Theme links (assets/, search/, the navigation) are never touched: outside the article only
`.ipynb`/`.md` links that resolve to a source file are rewritten. A processed file gets a marker
comment, so running the script twice (or after an incremental build) changes nothing.
"""
import posixpath
import re
import sys
from pathlib import Path

LINK = re.compile(r'(href|src)="([^"#?:]+?)(#[^"]*)?"')
# Colab-only lines of a notebook: «📖 Відкрити цей розділ у книзі · Зміст книги» at the top and «Повернутися до …» at the
# bottom lead from Colab back to the book. On the book's own page they point to itself, so they are removed there.
COLAB_ONLY = re.compile(
    r'(?:<hr\s*/?>\s*)?<p>📖 <a href="https://nikoriak\.dev/[^"]*">'
    r'(?:Відкрити (?:цей розділ|цю сторінку) [ув] книзі|Повернутися до (?:розділу [ув] книзі|книги))</a>'
    r' · <a href="https://nikoriak\.dev/[^"]*">Зміст книги</a></p>\s*')
COLAB_ONLY_EN = re.compile(
    r'(?:<hr\s*/?>\s*)?<p>📖 <a href="https://nikoriak\.dev/[^"]*">'
    r'(?:Open this (?:chapter|page) in the book|Back to the (?:chapter in the )?book)</a>'
    r' · <a href="https://nikoriak\.dev/[^"]*">Table of contents</a></p>\s*')
ROOT = Path(__file__).resolve().parent.parent
MARK = "<!-- postbuild_links -->"


def repo_url(root: Path) -> str:
    """`repo_url:` from mkdocs.yml (read as text: the file has python tags yaml.safe_load rejects)."""
    m = re.search(r"^repo_url:\s*(\S+)", (root / "mkdocs.yml").read_text(encoding="utf-8"), re.M)
    if not m:
        sys.exit("postbuild_links: repo_url not found in mkdocs.yml")
    return m.group(1).strip("'\"").rstrip("/")


def page_url(src: str) -> str:
    """docs-relative source path → site directory URL (use_directory_urls)."""
    stem = src.rsplit(".", 1)[0]
    if stem == "index" or stem.endswith("/index"):
        stem = stem[: -len("index")].rstrip("/")
        return stem + "/" if stem else ""
    return stem + "/"


def _github(repo: str, docs: Path, repo_path: str, target: str, frag: str, attr: str) -> str:
    full = ROOT / repo_path     # not docs.parent: the build gives a temporary copy of docs/
    kind = "tree" if full.is_dir() or target.endswith("/") else "blob"
    return f'{attr}="{repo}/{kind}/main/{repo_path}{frag}"'


def rewrite(html: str, src_dir: str, base_url: str, docs: Path, repo: str, pages_only: bool = False) -> str:
    """Rewrite source-relative links (as written in the .md/.ipynb/.html source in `src_dir`)."""
    def sub(m):
        attr, target, frag = m.group(1), m.group(2), m.group(3) or ""
        if target.startswith(("/", "data")) or "${" in target:
            return m.group(0)
        resolved = posixpath.normpath(posixpath.join(src_dir, target))
        if resolved.startswith("../"):  # outside docs/ → GitHub
            repo_path = resolved[3:]
            if pages_only or repo_path.startswith("../"):
                return m.group(0)
            return _github(repo, docs, repo_path, target, frag, attr)
        if resolved.endswith((".ipynb", ".md")) and (docs / resolved).exists():
            url = page_url(resolved)
            rel = posixpath.relpath(url or ".", base_url or ".")
            rel = "./" if rel == "." else rel + ("/" if url.endswith("/") and not rel.endswith("/") else "")
            return f'{attr}="{rel}{frag}"'
        if not pages_only and (docs / resolved).is_file():  # other files in docs/ (html, images)
            return f'{attr}="{posixpath.relpath(resolved, base_url or ".")}{frag}"'
        return m.group(0)

    return LINK.sub(sub, html)


def outside_to_github(html: str, base_url: str, docs: Path, repo: str) -> str:
    """Page-relative links (Zensical notebook body) that leave docs/ → GitHub."""
    def sub(m):
        attr, target, frag = m.group(1), m.group(2), m.group(3) or ""
        if target.startswith(("/", "data")) or "${" in target:
            return m.group(0)
        resolved = posixpath.normpath(posixpath.join(base_url, target))
        if resolved.startswith("../") and not resolved.startswith("../../"):
            return _github(repo, docs, resolved[3:], target, frag, attr)
        return m.group(0)

    return LINK.sub(sub, html)


def fix_links(site: Path, docs: Path, root: Path) -> None:
    """site: the built pages of one language, docs: the sources they were built from."""
    repo = repo_url(root)
    if not site.is_dir():
        sys.exit(f"postbuild_links: {site} not found, build the site first")
    done = 0

    for nb in sorted(docs.rglob("*.ipynb")):
        if ".ipynb_checkpoints" in nb.parts:
            continue
        src = nb.relative_to(docs).as_posix()
        url = page_url(src)
        out = site / url / "index.html"
        if not out.exists():
            continue
        html = out.read_text(encoding="utf-8")
        if MARK in html:
            continue
        start, end = html.find("<article"), html.rfind("</article>")
        if start < 0 or end < 0:
            continue
        src_dir, base = posixpath.dirname(src), url.rstrip("/")
        head, body, tail = html[:start], html[start:end], html[end:]
        if 'content="zensical' in head:
            head = rewrite(head, src_dir, base, docs, repo, pages_only=True)  # table of contents
            body = outside_to_github(body, base, docs, repo)
        else:  # MkDocs + mkdocs-jupyter: the body is as in the notebook
            body = rewrite(body, src_dir, base, docs, repo)
        body = COLAB_ONLY_EN.sub("", COLAB_ONLY.sub("", body))
        out.write_text(head + body + tail + MARK + "\n", encoding="utf-8")
        done += 1

    for p in sorted(docs.rglob("*.html")):
        rel = p.relative_to(docs).as_posix()
        out = site / rel
        if not out.exists():
            continue
        html = out.read_text(encoding="utf-8")
        if MARK in html:
            continue
        d = posixpath.dirname(rel)
        out.write_text(rewrite(html, d, d, docs, repo) + MARK + "\n", encoding="utf-8")
        done += 1

    print(f"postbuild_links: rewrote links in {done} pages")


if __name__ == "__main__":
    fix_links(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "site", ROOT / "docs", ROOT)
