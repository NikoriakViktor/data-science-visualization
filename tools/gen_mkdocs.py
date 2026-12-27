"""Generate mkdocs.yml (with nav from page titles) for a book. Usage: python tools/gen_mkdocs.py .  (run from the repo root after adding or renaming pages)"""
import json, re, sys
from pathlib import Path

root = Path(sys.argv[1]).resolve(); docs = root / "docs"
BOOKS = {
 "python-fundamentals": dict(
   name="Основи Python — Viktor Nikoriak",
   desc="Відкрита книга українською: Python від першої програми до ООП, алгоритмів і конкурентності. Інтерактивні схеми та ноутбуки Google Colab.",
   parts=[("Початок роботи", "01_start"), ("Основи мови", "02_basics"), ("Функції", "03_functions"),
          ("Програма: модулі, помилки, файли, тести", "04_program"), ("ООП і патерни", "05_oop"),
          ("Алгоритми та структури даних", "06_algorithms"), ("Конкурентність", "07_concurrency"),
          ("Інтерактивні схеми", "interactive"), ("Довідник", "reference")]),
 "data-science-visualization": dict(
   name="Data Science і візуалізація: від pandas до Dash — Viktor Nikoriak",
   desc="Безкоштовна книга українською: аналіз даних з Pandas, графіки Matplotlib, Seaborn і Plotly, SQL у DuckDB, дашборди Streamlit і Dash, практика в Colab.",
   en=dict(name="Data Science and Visualization: from pandas to Dash — Viktor Nikoriak",
           desc="A free book on data analysis with pandas, charts in Matplotlib, Seaborn and Plotly, SQL in DuckDB, Streamlit and Dash dashboards, with practice in Colab."),
   parts=None),
}
cfg = BOOKS[root.name]
SUB = {"projects": "Практичні завдання", "patterns": "Патерни (текстові версії схем)", "diagrams": "Діаграми",
       "python_core": "Python Core", "reference": "Довідник", "interactive": "Інтерактивні схеми",
       "practice": "Практика", "dashboards": "Дашборди: Streamlit і Dash", "01_pandas": "pandas: основи", "02_matplotlib": "Matplotlib",
       "03_seaborn_plotly": "Seaborn і Plotly", "04_real_datasets": "Реальні дані", "05_duckdb": "DuckDB і data lake"}

LABELS = {"Про книгу": "About the book", "Довідник": "Reference", "Практика": "Practice", "Дашборди: Streamlit і Dash": "Dashboards: Streamlit and Dash",
          "pandas: основи": "pandas basics", "Seaborn і Plotly": "Seaborn and Plotly", "Реальні дані": "Real data",
          "DuckDB і data lake": "DuckDB and the data lake"}   # menu label -> English; the titles of x.en.md / x.en.ipynb are added below

def title(p: Path) -> str:
    if p.suffix == ".ipynb":
        nb = json.loads(p.read_text(encoding="utf-8"))
        text = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "markdown")
    else:
        text = p.read_text(encoding="utf-8")
    m = re.search(r"^#\s+(.+)$", text, re.M)
    t = m.group(1) if m else p.stem.replace("_", " ")
    t = re.sub(r"[`*]", "", t)
    t = re.sub(r"^[^\wА-Яа-яІіЇїЄєҐґ(]+", "", t).strip()   # leading emoji
    return t.replace('"', "'")

# Menu labels (Ukrainian, English) of pages whose title is a search query. The text of the book says «розділ 1»,
# so the menu keeps the chapter numbers. A page without a label is named by its heading.
MENU = {
 "01_pandas_foundation": ("Розділ 1. Pandas", "Chapter 1. pandas"),
 "02_matplotlib": ("Розділ 2. Matplotlib", "Chapter 2. Matplotlib"),
 "03_seaborn_plotly": ("Розділ 3. Seaborn і Plotly", "Chapter 3. Seaborn and Plotly"),
 "04_real_datasets": ("Розділ 4. Очищення реальних даних", "Chapter 4. Cleaning Real Data"),
 "intro_pandas": ("Аналіз даних з pandas: огляд розділів 1–4", "Data Analysis with pandas: Chapters 1–4 in One Page"),
 "05_duckdb_data_lake": ("Розділ 5. DuckDB і data lake", "Chapter 5. DuckDB and the Data Lake"),
 "intro_duckdb": ("OLTP, OLAP і data lake: огляд розділу 5", "OLTP, OLAP and the Data Lake: Chapter 5 in One Page"),
 "duckdb_parquet_datalake": ("Довідник Parquet і Data Lake", "Parquet and Data Lake Reference"),
 "dashboards/streamlit": ("Streamlit: дашборд за 13 кроків", "Streamlit: a Dashboard in 13 Steps"),
 "dashboards/dash": ("Dash і Plotly: дашборд за 12 кроків", "Dash and Plotly: a Dashboard in 12 Steps"),
 "reference/dash_architecture": ("Архітектура Dash", "Dash Architecture"),
 "reference/data_analytics": ("Основи аналітики даних", "Data Analytics Basics"),
 "reference/streamlit": ("Довідник Streamlit", "Streamlit Reference"),
 "reference/streamlit_zero_to_hero": ("Streamlit від нуля: дашборд ресторану", "Streamlit from Zero: a Restaurant Dashboard"),
 "reference/dash_zero_to_hero": ("Dash від нуля: клік по графіку", "Dash from Zero: Clickable Charts"),
}

def label(p: Path) -> str:
    key = p.relative_to(docs).as_posix().rsplit(".", 1)[0]
    names = MENU.get(key.removesuffix(".en"))
    return names[key.endswith(".en")] if names else title(p)

def entries(folder: Path, indent: int):
    out = []; pad = " " * indent
    idx = folder / "index.md"
    if idx.exists() and folder != docs: out.append(f'{pad}- {folder.relative_to(docs).as_posix()}/index.md')  # the root index is «Про книгу» already
    ORDER = {"01_start": ["python_mental_model.md", "zen_of_python.md", "colab.md", "jupyter.md", "environment_setup.md",
                          "pycharm.md", "vscode.md", "01_first_program.ipynb", "troubleshooting.md"],
             "dashboards": ["streamlit.md", "dash.md"],
             # «Dash від нуля» builds on the Streamlit version, so it goes after it
             "reference": ["dash_architecture.md", "data_analytics.md", "streamlit.md", "streamlit_zero_to_hero.md", "dash_zero_to_hero.md"],
             # DS book root: the pandas overview closes chapters 1–4, the DuckDB overview and reference follow chapter 5
             "docs": ["01_pandas_foundation.ipynb", "02_matplotlib.ipynb", "03_seaborn_plotly.ipynb", "04_real_datasets.ipynb",
                      "intro_pandas.md", "05_duckdb_data_lake.ipynb", "intro_duckdb.md", "duckdb_parquet_datalake.md"]}
    order = ORDER.get(folder.name, [])
    key = lambda p: (order.index(p.name) if p.name in order else len(order), p.name)
    for p in sorted(folder.iterdir(), key=key):
        if p.is_file() and p.suffix in (".md", ".ipynb") and p.name != "index.md" and ".en." not in p.name:
            en = p.with_name(f"{p.stem}.en{p.suffix}")
            if en.exists(): LABELS[label(p)] = label(en)
            out.append(f'{pad}- "{label(p)}": {p.relative_to(docs).as_posix()}')
    for p in sorted(folder.iterdir()):
        if p.is_dir() and any(q.suffix in (".md", ".ipynb") for q in p.rglob("*")) and p.name not in ("img", "stylesheets", "javascripts", "classes"):
            out.append(f'{pad}- "{SUB.get(p.name, p.name)}":'); out += entries(p, indent + 2)
    return out

nav = ["nav:", "  - Про книгу: index.md"]   # the way back to nikoriak.dev is the menu bar in overrides/main.html
if cfg["parts"]:
    for label, d in cfg["parts"]:
        nav.append(f'  - "{label}":'); nav += entries(docs / d, 4)
else:
    nav += [l for l in entries(docs, 2) if not l.strip().startswith("- index.md")]
repo = root.name

def i18n(cfg) -> str:
    """English edition: x.en.md / x.en.ipynb beside the original. tools/build_site.py reads this block."""
    en = cfg.get("en")
    if not en: return ""
    labels = "".join(f'            {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}\n' for k, v in LABELS.items())
    return f"""  - i18n:
      docs_structure: suffix
      fallback_to_default: true
      languages:
        - locale: uk
          default: true
          name: Українська
          build: true
        - locale: en
          name: English
          build: true
          site_name: {json.dumps(en["name"], ensure_ascii=False)}
          site_description: {json.dumps(en["desc"])}
          copyright: '© 2026 Viktor Nikoriak · text — <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, code — MIT'
          nav_translations:
{labels}"""

yml = f"""site_name: "{cfg['name']}"
site_description: "{cfg['desc']}"
site_author: Viktor Nikoriak
site_url: https://nikoriak.dev/{repo}/
repo_url: https://github.com/NikoriakViktor/{repo}
repo_name: NikoriakViktor/{repo}
edit_uri: edit/main/docs/
copyright: '© 2026 Viktor Nikoriak · текст — <a href="https://creativecommons.org/licenses/by/4.0/deed.uk">CC BY 4.0</a>, код — MIT'
docs_dir: docs

theme:
  name: material
  custom_dir: overrides
  language: uk
  features:
    - navigation.tabs
    - navigation.sections
    - navigation.indexes
    - navigation.path
    - navigation.prune
    - navigation.footer
    - navigation.top
    - toc.follow
    - search.highlight
    - search.suggest
    - content.code.copy
    - content.action.edit
  palette:
    - media: "(prefers-color-scheme: light)"
      scheme: default
      primary: indigo
      accent: indigo
      toggle:
        icon: material/weather-night
        name: Темна тема
    - media: "(prefers-color-scheme: dark)"
      scheme: slate
      primary: indigo
      accent: indigo
      toggle:
        icon: material/weather-sunny
        name: Світла тема

markdown_extensions:
  - pymdownx.superfences:
      custom_fences:
        - name: mermaid
          class: mermaid
          format: !!python/name:pymdownx.superfences.fence_code_format
  - pymdownx.highlight:
      anchor_linenums: true
  - pymdownx.inlinehilite
  - admonition
  - pymdownx.details
  - pymdownx.tabbed:
      alternate_style: true
  - attr_list
  - md_in_html
  - tables
  - toc:
      permalink: true
      # keep Cyrillic in heading ids («## 0. Що таке патерн» → #0-що-таке-патерн), as the book's links expect;
      # the default slugify drops non-ASCII letters (→ #0, #_1)
      slugify: !!python/object/apply:pymdownx.slugs.slugify
        kwds:
          case: lower

extra_css:
  - stylesheets/extra.css
  - stylesheets/notebooks.css
  - stylesheets/share.css
extra_javascript:
  - javascripts/sidebars.js
  - javascripts/share.js

# Two builders read this file. Zensical (main) ignores `hooks:` and the search options below:
# after `zensical build` run tools/postbuild_links.py (it does notebook_links.py's job).
# MkDocs (fallback, requirements-mkdocs.txt) runs the hooks; postbuild_links.py then changes nothing.
hooks:
  - tools/mkdocs_hooks/uk_search.py
  - tools/mkdocs_hooks/notebook_links.py

plugins:
  - search:
      lang: en
      pipeline: [stemmer, stopWordFilter, trimmer]
  - mkdocs-jupyter:
      include: ["*.ipynb"]
      include_source: true
      execute: false
      include_requirejs: true
{i18n(cfg)}
extra:
  homepage: https://nikoriak.dev/
  telegram: ""        # the readers' group; an empty value hides the button under the pages
  social:
    - icon: fontawesome/brands/github
      link: https://github.com/NikoriakViktor

validation:
  nav:
    omitted_files: warn
  links:
    not_found: warn

"""
(root / "mkdocs.yml").write_text(yml + "\n".join(nav) + "\n", encoding="utf-8")
print("\n".join(nav))

