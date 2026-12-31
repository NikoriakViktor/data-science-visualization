"""Compare x.en.md with x.md and x.en.ipynb with x.ipynb: nothing may be lost or changed except the language.

Same headings (level + anchor), same code blocks in the same order (comments may differ), same link targets,
same table sizes and admonitions, and no Ukrainian text left outside code. A note that only the English page needs
goes between <!-- en-only --> and <!-- /en-only -->.

A notebook: the same cells with the same types and tags; code may differ only in comments and strings.

Usage:  python tools/check_translation.py [docs/page.en.md ...]      (default: every English page in docs/)
"""
from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
FENCE = re.compile(r"^( *)(`{3,})([^\n]*)\n(.*?)^\1\2[ ]*$", re.M | re.S)
EN_ONLY = re.compile(r"<!-- en-only -->.*?<!-- /en-only -->\n*", re.S)
CYRILLIC_STRING = re.compile(r"\"[^\"\n]*\"|'[^'\n]*'")
CYRILLIC = re.compile(r"[А-Яа-яІіЇїЄєҐґ]+")


def blocks(text: str) -> list[tuple[str, str]]:
    return [(m[3].split()[0] if m[3].split() else "text", m[4]) for m in FENCE.finditer(text)]


def shape(code: str) -> str:
    """The syntax tree of Python code. Strings are translated for the reader, so their text is not compared;
    a string that is a column, a file name or an option stays, and running the notebook proves it."""
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            node.value = ""
        if isinstance(node, ast.JoinedStr):
            node.values = [v for v in node.values if isinstance(v, ast.FormattedValue)]
    return ast.dump(tree)


def skeleton(kind: str, code: str) -> str:
    """Code without comments, docstrings and Ukrainian words: this part must not change."""
    if kind == "mermaid":
        return " ".join(re.findall(r"classDef \w+|^\s*class [\w,]+ \w+|-->|-\.->|--&gt;|subgraph", code, re.M))
    if kind == "text":
        return code
    code = "\n".join(line for line in code.split("\n") if not line.lstrip().startswith("%"))
    if kind in ("python", "py"):
        try:
            return shape(code)
        except SyntaxError:
            pass                                     # a fragment: compare the text
    code = re.sub(r'"""(.*?)"""', '""""""', code, flags=re.S)
    code = CYRILLIC_STRING.sub('""', code)
    code = re.sub(r"(?m)(^|\s)(#|--|//)\s.*$", "", code)
    return re.sub(r"\s+", " ", code).strip()


def plain(link: str) -> str:
    """A link without its language: /en/ of the books, .en. of a source file, /uk/ of the Python docs, the anchor."""
    # The English asyncio notebook includes the three separate Ukrainian lessons.
    if link.startswith("https://nikoriak.dev/python-fundamentals/en/07_concurrency/06_asyncio/#") and link.split("#", 1)[1] in {"table-seven", "two-seats"}:
        link = link.replace("/06_asyncio/", "/06c_promo/")
    link = re.sub(r"(nikoriak\.dev/[\w-]+/)en/", r"\1", link).replace("nikoriak.dev/en/", "nikoriak.dev/")
    link = link.replace("docs.python.org/uk/3/", "docs.python.org/3/").replace("/deed.uk", "/").replace(".en.", ".")
    return link.split("#")[0] or "#"


def facts(text: str) -> dict[str, list]:
    prose = FENCE.sub("", text)
    return {
        "headings": [(len(a), c or "") for a, c in re.findall(r"^(#{1,6}) .*?(\{ *#[\w-]+ *\})?\s*$", prose, re.M)],
        "links": sorted(plain(link) for link in re.findall(r"\]\(([^)\s]+)", prose)),
        "admonitions": re.findall(r"^ *([?!]{3}\+? \w+)", prose, re.M),
        "tabs": re.findall(r"^ *(===) ", prose, re.M),
        "tables": [row.count("|") for row in re.findall(r"^ *\|[-:| ]+\|\s*$", prose, re.M)],
        "table rows": [len(re.findall(r"^ *\|.*\|\s*$", prose, re.M))],
        "code": [(kind, skeleton(kind, code)) for kind, code in blocks(text)],
    }


def compare(source: str, target: str) -> list[str]:
    target = EN_ONLY.sub("", target)
    problems = []
    a, b = facts(source), facts(target)
    for n, (x, y) in enumerate(zip(a["code"], b["code"])):
        if x[0] == y[0] == "text" and CYRILLIC.search(x[1]) and x[1].count("\n") == y[1].count("\n"):
            b["code"][n] = x                         # a citation or a sketch may be translated, line by line
    for name in a:
        if a[name] != b[name]:
            where = next((i for i, (x, y) in enumerate(zip(a[name], b[name])) if x != y), min(len(a[name]), len(b[name])))
            show = lambda items: repr(items[where])[:300] if where < len(items) else "—"
            problems.append(f"{name}: {len(a[name])} vs {len(b[name])}, first difference #{where}\n    uk {show(a[name])}\n    en {show(b[name])}")
    prose = re.sub(r"`[^`\n]*`|<code>.*?</code>", "", FENCE.sub("", target))      # inline code first: it may hold quotes
    prose = re.sub(r"«[^»\n]*»|\"[^\"\n]*\"", "", prose)
    left = [f"{n}: {line.strip()[:120]}" for n, line in enumerate(prose.splitlines(), 1) if CYRILLIC.search(line)]
    if left:
        problems.append(f"Ukrainian outside code and quotes, {len(left)} lines:\n    " + "\n    ".join(left[:15]))
    return problems


def compare_notebooks(source: dict, target: dict) -> list[str]:
    a, b = source["cells"], target["cells"]
    if len(a) != len(b):
        return [f"{len(a)} cells vs {len(b)}"]
    problems = []
    for n, (x, y) in enumerate(zip(a, b)):
        tags = [c.get("metadata", {}).get("tags", []) for c in (x, y)]
        if x["cell_type"] != y["cell_type"] or tags[0] != tags[1]:
            problems.append(f"cell {n}: {x['cell_type']} {tags[0]} vs {y['cell_type']} {tags[1]}")
            continue
        uk, en = "".join(x["source"]), "".join(y["source"])
        if x["cell_type"] == "markdown":
            problems += [f"cell {n}: {p}" for p in compare(uk, en)]
        elif skeleton("python", uk) != skeleton("python", en):
            problems.append(f"cell {n}: the code changed, not only its comments and strings")
        if x["cell_type"] == "code":
            errors = [[o.get("ename") for o in c.get("outputs", []) if o["output_type"] == "error"] for c in (x, y)]
            if errors[0] != errors[1]:
                problems.append(f"cell {n}: errors {errors[0]} vs {errors[1]}")
            if bool(x.get("outputs")) != bool(y.get("outputs")):
                problems.append(f"cell {n}: output is {'missing' if x.get('outputs') else 'new'} in English")
    return problems


def check(en: Path) -> list[str]:
    uk = en.with_name(en.name.replace(".en.", ".", 1))
    source, target = uk.read_text(encoding="utf-8"), en.read_text(encoding="utf-8")
    if en.suffix == ".ipynb":
        return compare_notebooks(json.loads(source), json.loads(target))
    return compare(source, target)


def main(args: list[str]) -> int:
    failed = 0
    for page in [Path(a).resolve() for a in args] or sorted([*DOCS.rglob("*.en.md"), *DOCS.rglob("*.en.ipynb")]):
        problems = check(page)
        failed += bool(problems)
        print(("FAIL " if problems else "ok   ") + page.name)
        for problem in problems:
            print("  " + problem)
    return failed > 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
