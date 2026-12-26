"""Practice notebooks (docs/practice/): build helpers and a checker.

    python tools/practice.py check docs/practice/01_pandas/01_series.ipynb ...
        substitutes every solution into its task cell, runs the notebook and fails if any
        check cell raises; the notebook on disk is not changed.
    python tools/practice.py finalize docs/practice/01_pandas/01_series.ipynb ...
        the same run, then saves the notebook: example cells keep their real output,
        task and check cells are cleared (the reader starts from an empty answer).

A practice notebook is a list of cells with these tags (cell.metadata.tags):
    (first cell: markdown header(path) — Colab badge + link to this page in the book;
     last cell: markdown containing footer(path) — the way back to the book)
    setup     the shared first code cell (SETUP below): finds or downloads data/, installs packages
    task      the reader's cell: a placeholder such as `answer = ...  # ваш код`
    check     asserts that print «✅ ...» when the answer is right
    solution  markdown: <details><summary>Розв'язок</summary> + one ```python block + </details>
Untagged cells are explanations and worked examples; examples run and keep their output.
Each task cell is followed (in this order) by its check cell and its solution cell.
"""
from __future__ import annotations

import copy
import re
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent
REPO = "NikoriakViktor/data-science-visualization"

SETUP = '''# ☁️ Colab / новий комп'ютер: знайти або завантажити дані книги (папку data/) і встановити пакети
import importlib.util, os, subprocess, sys

REPO = "https://github.com/NikoriakViktor/data-science-visualization.git"
here = os.getcwd()
for up in ("", "..", "../..", "../../.."):              # локально: ноутбук відкрито з docs/practice/...
    if os.path.isdir(os.path.join(up, "data")):
        os.chdir(up or ".")
        break
else:                                                   # Colab: завантажити лише папку data/
    if not os.path.isdir("data-science-visualization"):
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse", REPO,
                        "data-science-visualization"], check=True)
        subprocess.run(["git", "-C", "data-science-visualization", "sparse-checkout", "set", "data"], check=True)
    os.chdir("data-science-visualization")

packages = {PACKAGES}
missing = [pip for module, pip in packages.items() if importlib.util.find_spec(module) is None]
if missing:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", *missing], check=True)
print("дані:", os.path.abspath("data"))'''

BOOK = "https://nikoriak.dev/data-science-visualization/"

COLAB_ROOT = "/content/data-science-visualization"

SOLUTION = re.compile(r"```python\n(.*?)```", re.S)


def badge(path: Path) -> str:
    rel = path.resolve().relative_to(ROOT).as_posix()
    return (f'<a href="https://colab.research.google.com/github/{REPO}/blob/main/{rel}" target="_parent">'
            '<img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>')


def is_english(path: Path) -> bool:
    return path.name.endswith(".en.ipynb")


def book_url(path: Path) -> str:
    """This notebook's page in the book on nikoriak.dev (docs/a/b.ipynb → …/a/b/, docs/a/b.en.ipynb → …/en/a/b/)."""
    rel = path.resolve().relative_to(ROOT / "docs").with_suffix("").as_posix()
    return BOOK + ("en/" + rel.removesuffix(".en") if is_english(path) else rel) + "/"


def header(path: Path) -> str:
    """First cell: the Colab badge and the way back to the book (Colab has no other link to it)."""
    if is_english(path):
        return f"{badge(path)}\n\n📖 [Open this page in the book]({book_url(path)}) · [Table of contents]({BOOK}en/)"
    return f"{badge(path)}\n\n📖 [Відкрити цю сторінку в книзі]({book_url(path)}) · [Зміст книги]({BOOK})"


def footer(path: Path) -> str:
    """Last cell: back to the book."""
    if is_english(path):
        return f"---\n\n📖 [Back to the book]({book_url(path)}) · [Table of contents]({BOOK}en/)"
    return f"---\n\n📖 [Повернутися до книги]({book_url(path)}) · [Зміст книги]({BOOK})"


def setup_code(packages: dict[str, str]) -> str:
    return SETUP.replace("{PACKAGES}", repr(packages))


def tags(cell) -> list[str]:
    return cell.get("metadata", {}).get("tags", [])


def with_solutions(nb):
    """A copy of the notebook in which every task cell holds its solution."""
    run = copy.deepcopy(nb)
    cells = run.cells
    for i, cell in enumerate(cells):
        if "task" not in tags(cell):
            continue
        sol = next((c for c in cells[i + 1:] if "solution" in tags(c)), None)
        if sol is None:
            raise SystemExit(f"task cell {i} has no solution cell after it")
        m = SOLUTION.search(sol.source)
        if not m:
            raise SystemExit(f"solution after task cell {i} has no ```python block")
        cell.source = m.group(1).rstrip()
    return run


def execute(path: Path):
    nb = nbformat.read(path, as_version=4)
    first = nb.cells[0]
    if first.cell_type != "markdown" or "colab.research.google.com/github" not in first.source:
        raise SystemExit(f"{path}: the first cell must be the Colab badge")
    if badge(path) not in first.source:
        raise SystemExit(f"{path}: the badge must point at this file:\n{badge(path)}")
    if header(path) not in first.source:
        raise SystemExit(f"{path}: the first cell must be practice.header(path)")
    last = nb.cells[-1]
    if last.cell_type != "markdown" or footer(path) not in last.source:
        raise SystemExit(f"{path}: the last cell must contain practice.footer(path)")
    run = with_solutions(nb)
    NotebookClient(run, timeout=600, kernel_name="python3",
                   resources={"metadata": {"path": str(path.parent)}}).execute()
    return nb, run


def main() -> int:
    if len(sys.argv) < 3 or sys.argv[1] not in ("check", "finalize"):
        print(__doc__)
        return 2
    mode, paths = sys.argv[1], [Path(p) for p in sys.argv[2:]]
    for path in paths:
        nb, run = execute(path)
        n_tasks = sum("task" in tags(c) for c in nb.cells)
        print(f"OK {path} — {n_tasks} tasks, all checks pass with the solutions")
        if mode == "finalize":
            for cell, done in zip(nb.cells, run.cells):
                if cell.cell_type != "code":
                    continue
                if {"task", "check"} & set(tags(cell)):
                    cell.outputs, cell.execution_count = [], None
                else:
                    cell.outputs, cell.execution_count = done.outputs, done.execution_count
            nb.metadata.setdefault("colab", {})["provenance"] = []
            text = nbformat.writes(nb).replace(str(ROOT), COLAB_ROOT)       # no local folders in the book
            path.write_text(text.rstrip("\n") + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
