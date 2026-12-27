# Streamlit vs Dash: Which Is Better for a Python Dashboard

**In short.** Choose Streamlit if this is your first dashboard or it must be shown quickly: it is written as an ordinary script. Choose Dash if there are many filters, they depend on each other or the calculations are heavy. Streamlit reruns the whole script on every action, and Dash calls only the function it needs.

What you already have: in five chapters Anna found answers in pandas and charts, and in chapter 5 she put the data into a lake with gold data marts. The finished dashboard of the book is described in the section [“Dash application”](../intro_pandas.md#architecture). Now you will learn how to build such a screen yourself.

Notebooks are Anna's desk. Marta Petrivna needs **one screen**: how much bread costs, where it gets more expensive the fastest and whether this can be trusted. This part of the book has two step-by-step guides to building such a screen in Python. They go from an empty folder to an app on the internet, on the same data as in the chapters.

| Guide | What we build | Steps | Code |
|---|---|---|---|
| [Streamlit step by step](streamlit.md) | “Bread by region”: filters, KPIs, Plotly charts, a table with CSV, three pages | 13 | [`streamlit-bread-dashboard`](https://github.com/NikoriakViktor/streamlit-bread-dashboard) |
| [Dash and Plotly step by step](dash.md) | “Overview” and “Prices and exchange rate”: callbacks, a chain of filters, KPIs, tabs, two pages | 12 | [`projects/dash_bread/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread) |

Each step is a separate working file: run it, look at what changed, then read the explanation. Both guides have tests (pytest) and deployment: Streamlit Community Cloud or Docker for Streamlit; gunicorn, Render or Docker for Dash.

The Streamlit dashboards live in separate repositories: you can clone, run or host each one in the cloud without the rest of the book. The Dash dashboards are in the `projects/` folder of the book's repository. All of them have tests and `requirements.txt`.

Each chapter shows the whole path: whose question it is, the first attempt and where it broke, the code, how it works, why it is done exactly this way and with which tool.

| Dashboard | Who Anna builds it for | Data | Chapter | Code |
|---|---|---|---|---|
| **Bread by region** | Marta Petrivna, head of the fund: where to take bread first | WFP prices, 24 oblasts | [Streamlit step by step](streamlit.md) | [`streamlit-bread-dashboard`](https://github.com/NikoriakViktor/streamlit-bread-dashboard) |
| **Bistro Analytics** in Streamlit | Iryna, owner of the “Smachno” café: how much Saturday brings | 244 restaurant receipts | [Streamlit from zero](../reference/streamlit_zero_to_hero.md) | [`streamlit-restaurant-dashboard`](https://github.com/NikoriakViktor/streamlit-restaurant-dashboard) |
| **Bistro Analytics** in Dash | Iryna too: press Friday and see its bills | the same 244 receipts | [Dash from zero](../reference/dash_zero_to_hero.md) | [`projects/dash_bistro/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bistro) |
| **Bread basket** | Marta Petrivna: the price of a product over the years and next to the dollar rate | WFP prices, FAO exchange rate | [Dash step by step](dash.md) | [`projects/dash_bread/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread) |

**Bistro Analytics is built twice, with both tools and the same `pipeline.py`.** Go through the two stories one after the other, and you will see the difference in code, not in a description.

## How they differ

The main difference is what happens when the user changes a filter.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph ST ["Streamlit: the script runs again"]
        direction LR
        S1["the user chose<br>«Milk»"] --> S2["the whole script<br>from top to bottom"]
        S2 --> S3["st.cache_data:<br>the CSV is not read again"]
        S3 --> S4["the page is<br>drawn again"]
    end
    subgraph DA ["Dash: a callback is called"]
        direction LR
        D1["the user chose<br>«Milk»"] --> D2["only the callback<br>where this is an Input"]
        D2 --> D3["it returns<br>a new figure"]
        D3 --> D4["only dcc.Graph<br>is updated"]
    end
    ST ~~~ DA

    class S1,D1 step
    class S2,D2 warning
    class S3,D3 step
    class S4,D4 success
```

| | Streamlit | Dash |
|---|---|---|
| How you write it | an ordinary script from top to bottom | a layout made of components + callbacks |
| What happens on an action | the whole script runs again | only the needed callback is called |
| State between actions | `st.session_state` | component values, `dcc.Store` |
| Control over the interface and behaviour | less | more: every component and every dependency is explicit |
| Server | Streamlit's own server | Flask: `gunicorn app:server` |
| Free hosting out of the box | Streamlit Community Cloud | any hosting for Python web apps |

## How to choose

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Q1{"show an analysis<br>quickly, to one person?"}
    Q2{"many connected<br>filters and widgets?"}
    Q3{"heavy computation<br>on every action?"}
    ST["Streamlit"]
    DA["Dash"]
    Q1 -->|yes| Q3
    Q1 -->|no| Q2
    Q3 -->|no| ST
    Q3 -->|yes| DA
    Q2 -->|yes| DA
    Q2 -->|no| ST

    class Q1,Q2,Q3 decision
    class ST,DA success
```

Start with Streamlit if you have not built web apps yet: your first working screen will be ready in a few steps. Move to Dash when running the whole script again becomes slow, or when you need complex dependencies between elements. This is why the book's dashboard with eight tabs ([“Dash application”](../intro_pandas.md#architecture)) is built with Dash.

Reference pages to go deeper: [Streamlit: all functions](../reference/streamlit.md), [Streamlit from zero](../reference/streamlit_zero_to_hero.md), [Dash from zero](../reference/dash_zero_to_hero.md), [Dash architecture](../reference/dash_architecture.md).

## Next

Start with [Streamlit Dashboard Tutorial: a Python App in 13 Steps](streamlit.md). You get a first working screen at the very first step. You will also need the model “the script runs again from top to bottom” later, to see what Dash changes.
