# Streamlit vs Dash: Which Is Better for a Python Dashboard

## Who still needs a call? { #dispatch }

On Wednesday Marta Petrivna brought in yesterday’s three printouts.

“I labelled all three,” Solomiia said. “Eight, sixteen, twenty-four. Does it make sense now?”

“Yes. Who should I have called at 10:03 if I only wanted to check on the school?”

Solomiia opened the [trip log](../05b_replay.ipynb). A minute later she pointed to R4.

“Can I try now?” Marta took the mouse.

Solomiia moved aside. Marta clicked the number eight in the report on screen. Nothing happened.

“I checked yesterday that anyone could reproduce my calculation,” Solomiia said quietly. “And you can’t even move the clock forward three minutes without me.”

Anna gave her two slips of paper.

“On one, write down what Marta changed in the question. On the other, what you had to recalculate.”

“She can choose the time and community herself. I keep filtering requests, adding up parcels and checking whose confirmation is missing. One function could do all of that. It should change the heading too, or we’ll have a new total with the old time.”

“Now you have a design for an **interactive dashboard**,” Anna said.

### Try it with four requests

Open the [two apps using the same data](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dispatch). In this exercise Mill and School represent two fictional communities with one stop each. All times are Kyiv time. Run the following commands from the book repository root in a Python 3.10+ virtual environment. One app is enough to start.

```bash
cd projects/dispatch
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

For Dash, run `python dash_app.py` in another terminal from `projects/dispatch`. Open the address printed by the terminal. Switch to EN at the top of the page.

1. Keep November 3 and 10:00. Switch from confirmations to the revised delivery log. Why does eight become sixteen and the call list disappear?
2. Choose School. Return to confirmations. Move from 10:00 to 10:03. Who disappeared from the call list?
3. Select November 4. Can you put zero where yesterday’s number was?

??? success "What Marta saw"

    At 10:00 the fund hadn’t heard about R2 yet. It appears in the revised log available at 11:00. For School, zero parcels were confirmed at 10:00 and four at 10:03. Only R4 still needed a call. There’s no log for November 4, so we can’t calculate a count.

Marta handed the laptop back to Solomiia.

“Could we do that with prices too? Let me pick the month?”

“I’ll draw it,” Solomiia said. “Tell me where you look first.”

## Where does bread cost the most?

“Chernivtsi,” Marta Petrivna said.

“Lviv,” Solomiia said at the same time.

Anna turned the laptop towards herself. There were three bars on the screen. The longest one did belong to Chernivtsi.

“Marta Petrivna, what were you looking for?”

“Where bread costs the most.”

“I was trying to show where the price went up the most,” Solomiia said.

“Where did you write that?”

Solomiia looked at her title. “Bread.”

## Who will open the dashboard and what will they do next? { #audience }

Marta Petrivna put a sheet of paper with three phone numbers next to the laptop.

“My meeting starts in ten minutes. I have time to call one bakery. I want to check whether we need to revise the budget for our next purchase.”

“What if Chernivtsi was expensive last month too?”

“We’ve already allowed for that. Where did the price rise most in percentage terms?”

Here’s the first draft of the dashboard, in one sentence.

> Before the meeting, Marta compares two consecutive months across three cities to decide which supplier to call first for a price check.

A dispatcher sending out a van would also need stock levels, requests and travel times. A retail market price gives Marta a reason to call. The bakery will tell her the contract price.

## Which number goes at the top? { #metrics }

Look at the [WFP file](https://github.com/NikoriakViktor/data-science-visualization/blob/main/data/wfp_food_prices_ukr.csv). We’ll use retail rye bread prices in hryvnias per kilogram. Some rows give a price per loaf. Skipping `unit` could leave us comparing different amounts of bread.

| Market | July 2026, UAH/kg | August 2026, UAH/kg | Monthly change |
|---|---:|---:|---:|
| Chernivtsi | 80.39 | 80.44 | +0.06% |
| Lviv | 56.20 | 59.13 | +5.21% |
| Ternopil | 47.92 | 47.92 | 0.00% |

“Lviv went up by two hryvnias and ninety-three kopecks. Five percent of what?”

“Of July’s price. If you hadn’t asked, I’d have left just the percentage on the screen.”

For Lviv, `(59.13 - 56.20) / 56.20 × 100 ≈ 5.21%`. This **relative change** is the key performance indicator (KPI) for deciding whom to call. Both prices stay beside it so Marta can check the calculation. A third number, **3 of 3**, tells her how many selected cities have both prices.

“So Lviv is where we’ll have the biggest shortfall,” Anna said.

“How many kilos do we order there?” Solomiia asked.

Marta Petrivna picked up a napkin.

“Suppose it’s ten. And a thousand in Chernivtsi. How much extra would we spend if we bought the same quantities at the prices on screen?”

**Work out both amounts before reading on.**

“Lviv, twenty-nine hryvnias and thirty kopiykas. Chernivtsi … five kopiykas times a thousand. Fifty hryvnias!”

Anna looked at the napkin.

“I was about to copy that ranking straight into the budget. I’m glad you asked about the kilos.”

“So who do I call?” Marta Petrivna glanced at her watch.

“For your first question, Lviv. For the budget, I need the purchasing plan and the contract prices. We just made those quantities up.”

## What catches the eye first? { #hierarchy }

Solomiia covered the bottom of the screen with her hand. Try it yourself. Can Marta pick the right number to dial with what’s left?

![Rye bread in August 2026. Lviv leads on price growth at 5.21%, Chernivtsi on price at 80.44 UAH per kg. All three cities have data.](bread-comparison.en.svg)

“Lviv,” Marta Petrivna said. “But Chernivtsi still has the longest bar.”

“Yes. Read the heading above the bars.”

“August price. I see it now.”

That’s **visual hierarchy**. Position, size and contrast suggest what to read first and where to check the answer.

- **At the top**, the product, month and unit survive a screenshot even when the filters are hidden.
- **On the dark background**, the city and percentage form one answer. On a phone, put the two prices underneath.
- **Below**, bar lengths compare prices from a common zero, sorted by price. Percentages have their own heading and column.
- **Colour** helps locate Lviv again. The city name in the headline and the exact value in the row still identify it in a black-and-white printout.

### Test the design on another month

“Now select April,” Anna said.

“Lviv is 53.91. And March… The last price I can find is December’s. Should I compare with December?”

“What would the heading above the percentage say?”

For April 2026, keep Lviv’s price and label it **“March price unavailable”**. Only 2 of 3 cities can be compared. Ternopil really had a 0% change in August. Lviv’s April change is unknown. Make that distinction visible.

### One calculation for both apps

Run this from the project folder containing `data/wfp_food_prices_ukr.csv` with pandas installed. The file spells Ternopil as `Ternopyl`. The function takes two calendar months and returns every selected market even if rows are missing.

```python
import pandas as pd

raw = pd.read_csv("data/wfp_food_prices_ukr.csv")
rye = raw.loc[
    raw["commodity"].eq("Bread (rye)") & raw["unit"].eq("KG")
    & raw["currency"].eq("UAH") & raw["pricetype"].eq("Retail")
    & raw["priceflag"].eq("actual")
].copy()
rye["month"] = pd.to_datetime(rye["date"]).dt.to_period("M")

def compare(month, markets):
    end = pd.Period(month, freq="M")
    months = [end - 1, end]
    selected = rye.loc[rye["market"].isin(markets) & rye["month"].isin(months)]
    prices = selected.pivot(index="market", columns="month", values="price")
    prices = prices.reindex(index=markets, columns=months)
    prices.columns = ["previous", "current"]
    base = prices["previous"].where(prices["previous"] > 0)
    prices["change_pct"] = (prices["current"] - base) / base * 100
    return prices

cities = ["Chernivtsi", "Lviv", "Ternopyl"]
aug = compare("2026-08", cities)
apr = compare("2026-04", cities)
print(aug.round(2))
print(apr.round(2))
assert aug["current"].idxmax() == "Chernivtsi"
assert aug["change_pct"].idxmax() == "Lviv"
assert round(aug.loc["Lviv", "change_pct"], 2) == 5.21
assert aug.loc["Ternopyl", "change_pct"] == 0
assert pd.isna(apr.loc["Lviv", "change_pct"])
assert apr["change_pct"].count() == 2
```

`pivot` expects one price per market and month. If it finds two, it stops. Inspect the source before deciding how to average. `reindex` keeps a place for the missing month. Round for display after comparing values.

### Try to break your dashboard

Select only Lviv in April. Then clear the city selection. What must disappear from the previous screen? Write both messages before opening the answer.

??? success "What Marta should see"

    For Lviv show “53.91 UAH/kg. March price unavailable.” Coverage is 0 of 1. With no cities selected, clear the previous prices and chart and prompt “Select at least one city”. Before looking for a leader, check for positive changes. If all prices fell or stayed flat, say “No increase among comparable cities”. Show all cities tied for the largest increase.

### A screenshot without the mouse { #print-check }

Taras sent Marta Petrivna screenshots of the dashboard for April and August. The April chart showed a dash beside Lviv.

“Does that mean the price stayed the same?” she asked.

“Hover over the dash,” Anna said.

“Anna, I’m holding a sheet of paper.”

Solomiia opened the dashboard on her phone. She tapped the dash. Nothing happened there either.

**Try reading your dashboard three ways.** Print it in one colour, open it on a narrow screen, then read just the text and table. Can you still distinguish an unchanged price from a missing comparison?

- Keep the month and unit beside the value. Write “Ternopil · August · 0% change” and “Lviv · April · March price missing”. Place these labels outside the tooltip.
- Use different markers and line patterns along with colour. If two lines finish together, give them one shared label or move the labels apart.
- Put the key finding in a sentence and offer the underlying values as a table with column headings. A monochrome print checks reliance on colour. It doesn’t test keyboard navigation or how a screen reader reads the page.

Solomiia handed the new copy to Marta Petrivna.

“Which market do we call?”

“Lviv. I need the March price. I can see that Ternopil’s August price was the same as July’s.”

[Practise with a cropped axis, a confidence interval and two crossing lines](../02a_visual_checks.ipynb)

## From sketch to app { #implementation }

“Can I write the code for the buttons now?” Solomiia asked.

“Which buttons?”

Solomiia looked at the sheet. She’d circled the month and the cities. Everything else should update together.

This mock-up is a three-market exercise. The tutorials extend the task to regions and other products. The first Streamlit example compares annual averages. Change the period labels and coverage checks along with the calculation.

| Guide | What we build | Steps | Code |
|---|---|---|---|
| [Streamlit step by step](streamlit.md) | “Bread by region”: filters, KPIs, Plotly charts, a table with CSV, three pages | 13 | [`streamlit-bread-dashboard`](https://github.com/NikoriakViktor/streamlit-bread-dashboard) |
| [Dash and Plotly step by step](dash.md) | “Overview” and “Prices and exchange rate”: callbacks, a chain of filters, KPIs, tabs, two pages | 12 | [`projects/dash_bread/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread) |

Each step is a separate working file: run it, look at what changed, then read the explanation. Both guides have tests (pytest) and deployment: Streamlit Community Cloud or Docker for Streamlit; gunicorn, Render or Docker for Dash.

The full Streamlit price and café dashboards live in separate repositories: you can clone, run or host each one in the cloud without the rest of the book. The Dash dashboards are in the `projects/` folder of the book's repository. All of them have tests and `requirements.txt`.

Each chapter shows the whole path: whose question it is, the first attempt and where it broke, the code, how it works, why it is done exactly this way and with which tool.

| Dashboard | Who Anna builds it for | Data | Chapter | Code |
|---|---|---|---|---|
| **Bread by region** | Marta Petrivna, head of the fund: where to check rising prices | WFP prices, 24 oblasts | [Streamlit step by step](streamlit.md) | [`streamlit-bread-dashboard`](https://github.com/NikoriakViktor/streamlit-bread-dashboard) |
| **Bistro Analytics** in Streamlit | Iryna, owner of the “Smachno” café: how much Saturday brings | 244 restaurant receipts | [Streamlit from zero](../reference/streamlit_zero_to_hero.md) | [`streamlit-restaurant-dashboard`](https://github.com/NikoriakViktor/streamlit-restaurant-dashboard) |
| **Bistro Analytics** in Dash | Iryna too: press Friday and see its bills | the same 244 receipts | [Dash from zero](../reference/dash_zero_to_hero.md) | [`projects/dash_bistro/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bistro) |
| **Bread basket** | Marta Petrivna: the price of a product over the years and next to the dollar rate | WFP prices, FAO exchange rate | [Dash step by step](dash.md) | [`projects/dash_bread/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread) |

**Bistro Analytics is built twice, with both tools and the same `pipeline.py`.** Go through the two stories one after the other, and you will see the difference in code, not in a description.

### Streamlit: a Dashboard in 13 Steps { #streamlit-lessons }

- [1. Streamlit in 13 lessons. Run your first app](streamlit.md)
- [2. Why Streamlit reruns your script](streamlit_02_rerun.md)
- [3. How st.cache_data works in Streamlit](streamlit_03_cache.md)
- [4. Streamlit sidebar filters](streamlit_04_filters.md)
- [5. Streamlit KPI cards and price changes with st.metric](streamlit_05_kpi.md)
- [6. Plotly charts in Streamlit](streamlit_06_charts.md)
- [7. Streamlit tables and CSV downloads](streamlit_07_csv.md)
- [8. Streamlit layouts with tabs and columns](streamlit_08_layout.md)
- [9. Reset Streamlit filters with st.session_state](streamlit_09_state.md)
- [10. Build a multipage Streamlit app](streamlit_10_pages.md)
- [11. Set a Streamlit theme in config.toml](streamlit_11_theme.md)
- [12. Test Streamlit with pytest and AppTest](streamlit_12_tests.md)
- [13. Deploy Streamlit with Community Cloud and Docker](streamlit_13_deploy.md)

### Dash and Plotly: a Dashboard in 12 Steps { #dash-lessons }

- [1. Dash and Plotly in 12 lessons. Your first app](dash.md)
- [2. Dash layout and the component tree](dash_02_layout.md)
- [3. Loading CSV data in Dash](dash_03_data.md)
- [4. Display a Plotly figure in Dash with dcc.Graph](dash_04_graph.md)
- [5. Your first Dash callback with Input and Output](dash_05_callback.md)
- [6. Dash State and Input. Update on a button click](dash_06_state.md)
- [7. Chained callbacks and dependent filters in Dash](dash_07_chain.md)
- [8. Dash KPI cards and CSS](dash_08_kpi.md)
- [9. Dash tabs and shared data with dcc.Store](dash_09_store.md)
- [10. Dash Pages and a map of Ukraine with Dash Leaflet](dash_10_pages.md)
- [11. Testing Dash data, callbacks and the interface](dash_11_tests.md)
- [12. Deploy Dash on Render and run it in Docker](dash_12_deploy.md)

## How they differ

Change the month in our sketch. The heading, city, prices, percentages and coverage count must update together. Imagine the result if you forget the heading. The diagram below shows a simpler case with one chart and a product filter.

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
| Filter change in this example | the script runs from top to bottom | callbacks that depend on the filter run |
| State between actions | `st.session_state` | component values, `dcc.Store` |
| Control over the interface and behaviour | less | more: every component and every dependency is explicit |
| Server | Streamlit's own server | Flask: `gunicorn app:server` |
| Example hosting option | Streamlit Community Cloud | Render |

## How to choose

Solomiia chose **Streamlit** for the first version. After the month and cities are selected, she calls `compare` once and builds the screen from the resulting table. She can cache the CSV read separately.

“Now I want to click Lviv and see its prices for the whole year,” Marta Petrivna said. “Keep the other cities where they are.”

Try **Dash** for that interaction. One function (a callback) takes the month and cities and updates the overview. Another takes the selected point and period and shows the market history. If Lviv leaves the selection, clear its history too. Dash lets you spell out these dependencies.

See how the [book’s Dash app](../intro_pandas.md#architecture) handles interactions.

Reference pages to go deeper: [Streamlit: all functions](../reference/streamlit.md), [Streamlit from zero](../reference/streamlit_zero_to_hero.md), [Dash from zero](../reference/dash_zero_to_hero.md), [Dash architecture](../reference/dash_architecture.md).

## Next

Start with [Streamlit Dashboard Tutorial: a Python App in 13 Steps](streamlit.md). You get a first working screen at the very first step. You will also need the model “the script runs again from top to bottom” later, to see what Dash changes.
