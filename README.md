# Data Science і візуалізація

**Від pandas до дашборда на Dash.**

Відкрита книга українською. Автор — **Viktor Nikoriak**.

📖 Читати онлайн: **https://nikoriakviktor.github.io/data-science-visualization/**

Кожен розділ — ноутбук Jupyter у `docs/`, який можна відкрити в Google Colab кнопкою на початку сторінки.

## Структура репозиторію

| Шлях | Що там |
|---|---|
| `docs/` | текст книги: ноутбуки (`.ipynb`), сторінки (`.md`), інтерактивні схеми (`.html`) |
| `projects/` | код практичних проєктів до розділів |
| `data/` | дані для прикладів |
| `tools/` | допоміжні скрипти збірки сайту |

## Локальна збірка

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-docs.txt
mkdocs serve
```

Сайт публікується на GitHub Pages автоматично після push у `main` (`.github/workflows/docs.yml`).

## Ліцензія

Текст книги — CC BY 4.0 ([LICENSE-CONTENT.md](LICENSE-CONTENT.md)), код — MIT ([LICENSE](LICENSE)).
