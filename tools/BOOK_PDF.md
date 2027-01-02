# Data Science і візуалізація: від pandas до дашборда на Dash · українське видання

У GitHub Actions виберіть **Ukrainian book PDF** → **Run workflow**. Після злиття в main збірка також запускається під час зміни книги, навігації, ліцензій або генератора та для тегів v*. Завантажте артефакт зі сторінки запуску впродовж 60 днів. Для постійного архіву збережіть увесь вміст ZIP разом.

## Локальна збірка

Linux, Python 3.12 і шрифти DejaVu. Виконуйте з кореня чистої довіреної копії у віртуальному середовищі.

```sh
pip install -r requirements-pdf.txt
python -m playwright install --with-deps chromium --only-shell
curl -fsSL --retry 3 https://cdn.jsdelivr.net/npm/mermaid@11.12.0/dist/mermaid.min.js -o mermaid.js
curl -fsSL --retry 3 https://cdn.jsdelivr.net/npm/plotly.js-dist-min@3.1.0/plotly.min.js -o plotly.js
python tools/book_pdf.py
(cd dist && sha256sum -c SHA256SUMS)
```

Генератор перевіряє контрольні суми Mermaid і Plotly. Порядок сторінок задає nav у mkdocs.yml. Кожне українське джерело Markdown або Jupyter входить один раз. Додайте нові сторінки в навігацію перед збіркою. У PDF є закладки, збережені текстові результати, PNG і статичні копії графіків із JSON у збережених викликах Plotly.newPlot. Код ноутбуків не виконується. Інтерактивні HTML-схеми доступні за посиланнями. У разі помилки Mermaid лишається текст схеми. Вебсторінки, які створюються лише під час збирання сайту, та зовнішні проєкти до друкованої редакції не входять.

У dist зберігаються Data-Science-Visualization-UK.pdf, edition.json з Git SHA та діапазонами сторінок і SHA256SUMS. До архіву також входять CITATION.cff, citation.txt та zenodo-draft.json. Контрольна сума ідентифікує конкретний файл. Перед поданням перевірте верстку і звірте кількість сторінок із заявою. Особисті дані, заяви та квитанції зберігайте приватно.

[Оформлення Nikoriak DevBooks, цитування та метадані Zenodo](../publishing/README.md)
