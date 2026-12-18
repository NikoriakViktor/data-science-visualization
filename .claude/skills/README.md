# Skills для Claude Code у цьому репозиторії

| Skill | Звідки | Ліцензія | Для чого |
|---|---|---|---|
| `data-science-teaching` | власний | CC BY 4.0 / MIT, як книга | методика, структура розділів, стиль, перевірки |
| `dash-app-dev` | Plotly Cloud CLI 0.6.0: `plotly app scaffold . --update --harness claude` (пакет `plotly-cloud`) | — | розробка й візуальна перевірка Dash через `dash_duo` |
| `developing-with-streamlit` | копія skill, що постачається зі Streamlit 1.68 (`streamlit skills`) | Apache-2.0 | Streamlit: віджети, стан, кешування, тести, дизайн |
| `matplotlib`, `seaborn` | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) (коміт `157fc7b`, 14.12.2026) | MIT (`LICENSE` у теці) | Figure/Axes/Artist, типи графіків, subplots, стилі, експорт; статистичні графіки Seaborn |
| `pandas-pro` | [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) v1.1.0, baseline pandas 3.0 | MIT (`pandas-pro/LICENSE`) | pandas: очищення, groupby, merge, продуктивність |

Оновлення: Dash — повторити `plotly app scaffold . --update --harness claude`; Streamlit — скопіювати
`streamlit/.agents/skills/developing-with-streamlit/` з нової версії бібліотеки
(`streamlit skills` у режимі проєкту створює символічні посилання на встановлений пакет, тому в git вони не підходять).

## DuckDB

Офіційний плагін DuckDB (9 skills: `read-file`, `query`, `attach-db`, `convert-file`, `duckdb-docs`, `spatial`,
`s3-explore`, `install-duckdb`, `read-memories`) ставиться командами в самому Claude Code:

```text
/plugin marketplace add duckdb/duckdb-skills
/plugin install duckdb-skills@duckdb-skills
```

`read-memories` шукає по журналах попередніх сесій Claude Code на твоєму комп'ютері.
