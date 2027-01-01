!!! info "Reference for the part “Data analysis with pandas”"
    The theory behind the part with notebooks and a Dash app on real data is [Data analysis with pandas](../intro_pandas.md). Run the “on real data” examples from the root of the book repository: the files are in `data/`.

# Data Analytics Basics: 4 Types with Examples in pandas

**In short.** Data analytics turns numbers into decisions. It has four types: descriptive says what happened, diagnostic says why, predictive says what may happen, prescriptive says what to do. Always start with a person's question, not with the table.

---

## 📖 Meet the people: who will tell this story

This reference is not a list of definitions. It is the story of one analyst. You will see each idea the way it appears at work: first a question from a real person, then a table, then code, and only at the end a rule.

!!! note "📖 Story"
    Go back a few months to Anna’s first Monday at the charity. She hasn’t met Solomiia yet.

    **Anna** has just started as an analyst at the **“Bread Basket”** charity fund, which delivers food boxes across Ukraine. She knows Python and a little pandas: about as much as you do after the [opening pandas lessons](../01_pandas_foundation.ipynb).

    **Marta Petrivna** is the head of the fund. Every day she decides where the truck goes and what is in it. She has little time: she does not need a table with 112 thousand rows, she needs the answer to “where do we deliver and why”.

    **Taras** is a volunteer. He collects prices at markets and sends Anna tables every week. They sometimes have zeros, `9999`, gaps and duplicates. Nobody means any harm: real data is always like that.

The data in the examples looks like the data in the book chapters (WFP prices): the columns `date`, `market`, `commodity`, `unit`, `price`. Here is the first table Taras sent to Anna:

```python
import pandas as pd

prices = pd.DataFrame({
    "date": pd.to_datetime(["2024-01-15", "2024-02-15", "2024-03-15", "2024-04-15"] * 3),
    "market": ["Kyiv"] * 4 + ["Lviv"] * 4 + ["Kharkiv"] * 4,
    "commodity": "Rye bread",
    "unit": "loaf",
    "price": [34.0, 34.5, 35.0, 35.5,
              32.0, 32.0, 32.5, 33.0,
              33.0, 35.0, 38.0, 41.0],
})
print(prices.head(6))
print("Rows:", len(prices))
```

```text
        date market  commodity  unit  price
0 2024-01-15   Kyiv  Rye bread  loaf   34.0
1 2024-02-15   Kyiv  Rye bread  loaf   34.5
2 2024-03-15   Kyiv  Rye bread  loaf   35.0
3 2024-04-15   Kyiv  Rye bread  loaf   35.5
4 2024-01-15   Lviv  Rye bread  loaf   32.0
5 2024-02-15   Lviv  Rye bread  loaf   32.0
Rows: 12
```

Twelve rows, three markets, four months. On this small table we will go all the way from raw numbers to a decision.

---

### One call before the meeting { #one-call }

Later, Anna handed the same table to Solomiia. Her first pencil note was still on the back. “Kharkiv. Call back.”

“Why Kharkiv?” Solomiia asked.

“See if you can reconstruct my calculation. Look at January and April.”

**Cover the answer with your hand.** How much did the price of one loaf go up in each market? Now suppose the foundation buys 100 loaves in Kyiv, 200 in Lviv and 10 in Kharkiv every month. Where did spending rise the most from January to April?

“Kharkiv went up by eight hryvnias, Kyiv by one and a half, Lviv by one. But for all the loaves … Kyiv, a hundred and fifty. Lviv, two hundred. Kharkiv, eighty. I’d call Lviv.”

“I’d asked Anna to check whether Taras had mixed up the loaf weights,” Marta Petrivna put in. “Which market would you check first?”

“Kharkiv. But I still get Lviv when I add up the money. If you’d just told me to start with the biggest, I could have made either call and defended it.”

Anna wrote **biggest** on the back of the sheet and handed her the pencil.

“Biggest what?”

“Rise per loaf if I’m checking a price. Increase in the bill if I’m planning the budget. And I made up those quantities for the exercise. I’d better ask the warehouse how much we actually buy.”

“You’ve just chosen a **metric** for each decision,” Anna said.

Solomiia wrote both endings beside Anna’s word. After “Call back” she added “Check loaf weight”. On a separate line she wrote “Get actual purchase quantities for the budget”.

**Check yourself.** If Kharkiv confirms the weight, can you sign off on the budget? Go back to the question and find three numbers missing from Taras’s file.

---

## 🎯 Three ideas from “Storytelling with Data” that you will need everywhere

Cole Nussbaumer Knaflic's book “Storytelling with Data” (and its workbook “Let's Practice!”) does not start with charts. It starts with **context**. We will start there too.

**1. Exploring ≠ explaining.** Analysis has two modes:

- **exploratory**: you open a hundred “oysters” yourself to find two or three “pearls”. You try charts, groupings and filters;
- **explanatory**: you show your audience **only the pearls**, not all the hundred opened oysters.

A typical beginner mistake is to bring Marta Petrivna all 40 charts that you built along the way. She wants to see one: the one that answers her question.

**2. The Big Idea is one sentence.** Before you open PowerPoint or Dash, put your main thought into one sentence that has:

- your **point of view** (not “here is the data” but “I think that…”);
- **what is at stake** (what happens if people act or do not act).

> ❌ “An analysis of bread prices for January–April 2024.”
> ✅ “Bread in Kharkiv is getting more expensive five times faster than in Kyiv. If we do not review the budget split now, in May we will feed a hundred families fewer than we could.”

**3. The 3-minute story.** Imagine that Marta Petrivna meets you in the corridor and has 3 minutes. Can you explain what you found, why it matters and what you suggest, without slides? If yes, you understand your data. If not, it is too early for charts.

??? question "Check yourself"
    Anna writes to Marta: “Here is a pivot table of prices at 27 markets for 2014–2024”. What is wrong from the Big Idea point of view?

    ??? success "Answer"
        There is no point of view and nothing at stake: this is a description of data, not a thought. Marta will have to search the table for the conclusion herself. Better: “Since 2022 oil prices have grown faster than the exchange rate, so we should switch to buying six months ahead”.

---

## 📊 The big picture of data analysis

The whole reference is about one path:

```mermaid
flowchart TD
    RawData[Raw Data] --> Noise[Noise]
    RawData --> Signal[Signal]
    Signal --> Patterns[Patterns]
    Patterns --> Insight[Insight]
    Insight --> Decision[Decision]
```

Raw data contains both noise and signal. The signal forms patterns, a pattern gives understanding (an insight), and an insight must end in a **decision**. If you did not get to a decision, the analysis stopped halfway.

---

## 1. What data analysis is (a deeper explanation)

People often get data analysis wrong.

### ❌ What data analysis is NOT

- **not just drawing pretty charts.** A nice chart without a conclusion is like a beautiful wrapper with no candy inside;
- **not applying math formulas blindly.** It is easy to compute `mean()`, but does the mean make sense right here?
- **not the technical job of writing code for a database.** SQL and pandas are tools, like a hammer for a carpenter; it is not the hammer that makes the furniture.

---

### ✅ What it really is

Data analysis is a **disciplined process of thinking and examining evidence**.
Its goal is to turn raw, messy numbers into knowledge
that leads to real actions and decisions.

An analyst is like a **detective**. A detective does not invent the criminal. They collect clues, check alibis and reject wrong versions. In the same way, an analyst collects numbers, tests hypotheses and rejects the explanations that the data does not support.

!!! note "📖 Story"
    On the very first day Marta Petrivna asks Anna: “Has bread become more expensive?” Anna opens Taras's table and sees that this simple question has four different answers, each one deeper than the one before.

---

### 🔍 Levels of analytics (Analytics Maturity Model)

To think like an analyst, you need to tell the levels of working with data apart. Together they form a **hierarchy of analytical maturity (Analytics Maturity Model)**. Each next level:

- is technically harder;
- gives deeper understanding;
- is more useful for decisions.

Compare it with a doctor. The thermometer shows 38.5°: that is a description. The doctor finds out that it is tonsillitis: a diagnosis. The doctor says, “Without treatment it will be 39.5° in three days”: a forecast. Then the doctor prescribes an antibiotic: a prescription, that is, a recommended action.

---

### 🧠 The overall architecture

```mermaid
flowchart LR
    Descriptive --> Diagnostic --> Predictive --> Prescriptive
```

---

### 📊 1.1. Descriptive Analytics: "What happened?"

**Key question:** *What happened?*

!!! note "📖 Story"
    “Has bread become more expensive?” Marta Petrivna asks. Anna does not guess, she calculates: the average price of a loaf at three markets in each month.

**An everyday example.** You open your banking app: “In April you spent 6,200 UAH on food, 12% more than in March”. This is pure descriptive analytics: a fact about the past, with no “why” at all.

```python
by_month = prices.groupby("date")["price"].mean()
print("Average loaf price by month:")
print(by_month.round(2))
change = (by_month.iloc[-1] / by_month.iloc[0] - 1) * 100
print(f"\nChange over 4 months: {change:+.1f}%")
```

```text
Average loaf price by month:
date
2024-01-15    33.00
2024-02-15    33.83
2024-03-15    35.17
2024-04-15    36.50
Name: price, dtype: float64

Change over 4 months: +10.6%
```

We have the answer: **yes, by 10.6%**. Twelve rows shrank to one number. This is the heart of descriptive analytics.

#### 📌 The point

This is the basic level. It focuses on:

* facts;
* historical data;
* the current state of the system.

#### ⚙️ Tools

* aggregation (`mean`, `sum`, `count`);
* BI systems (dashboards);
* SQL `GROUP BY` / pandas `groupby`.

#### 🧠 Mental model: “the rear-view mirror”

You see the road you have already driven very well, but you cannot see the turn ahead.

```mermaid
flowchart LR
    Data --> Aggregation --> KPI --> Dashboard
```

#### 📉 Typical results

* sales for the month = 1 million UAH;
* conversion = 3.2%;
* traffic fell by 20%;
* a loaf became 10.6% more expensive.

#### ⚠️ Limits

Descriptive analytics:

* **does not explain the reason** (“why +10.6%?”);
* **does not give a decision** (“so what do we do?”);
* **does not forecast** (“and in May?”).

??? question "Check yourself"
    The fund's dashboard shows “Boxes handed out this week: 1,240”. Which level of analytics is this, and which questions does it **not** answer?

    ??? success "Answer"
        Descriptive. It does not say why there are that many boxes (diagnostic), how many there will be next week (forecast) or how many to buy (recommendation).

---

### 🔍 1.2. Diagnostic Analytics: "Why did it happen?"

**Key question:** *Why did it happen?*

!!! note "📖 Story"
    “Ten percent is a lot,” Marta Petrivna says. “Why?” Anna suspects that the “average price” hides different stories of different cities. She breaks the average down by market (drill-down).

**An everyday example.** The class average in math fell from 9 to 8. The teacher looks at each student's grades and sees: nothing changed for twenty people, but three students who missed a month because of illness got 4. “The class now understands math worse” is a wrong explanation. The right one is “three students missed a topic”.

```python
# drill-down: break the "average" down by market
table = prices.pivot(index="market", columns="date", values="price")
first, last = table.columns[0], table.columns[-1]
growth = (table[last] - table[first]).sort_values(ascending=False)
print("Loaf price increase from January to April, UAH:")
print(growth)
print(f"\nKharkiv's share of the total growth: {growth['Kharkiv'] / growth.sum():.0%}")
```

```text
Loaf price increase from January to April, UAH:
market
Kharkiv    8.0
Kyiv       1.5
Lviv       1.0
dtype: float64

Kharkiv's share of the total growth: 76%
```

Here is the reason: **three quarters of the growth is Kharkiv alone**. In Kyiv and Lviv bread went up by 1–1.5 UAH, so it almost did not change. Now Anna can look for the cause in Kharkiv itself: more expensive flour, a damaged bakery, logistics.

#### 📌 The point

This is the level of searching for causes:

* analyzing relationships;
* breaking a system into parts;
* testing hypotheses.

#### ⚙️ Tools

* correlation analysis;
* root cause analysis;
* drill-down / slice & dice: breaking data down by dimensions (city, product, month);
* A/B analysis.

#### 🧠 Mental model: “an X-ray of the system”

From outside you only see the “temperature”, but an X-ray shows which bone is broken.

```mermaid
flowchart TD
    Problem --> Decompose --> Analyze --> RootCause
```

#### 📉 How the answer changes

Before: *sales fell.*

After: *they fell because*

* mobile traffic ↓ (an app update broke the shopping cart);
* SEO ↓ (the site dropped out of search for a key query);
* competitors ↑ (the neighbors are running a sale).

#### ⚠️ Limits

* it does not give an exact forecast;
* it can be wrong because of **false correlations** (“in months when more ice cream is sold, more people drown”: heat causes both, neither causes the other);
* it can be wrong because of **noise**: with 3–4 points it is easy to take a random jump for a cause.

??? question "Check yourself"
    The average price of buckwheat in the country did not change. Does this mean it did not change at any market?

    ??? success "Answer"
        No. A price rise in some cities could be balanced by a price drop in others. That is why diagnostics starts by breaking the average into parts.

---

### 🔮 1.3. Predictive Analytics: "What may happen?"

**Key question:** *What may happen?*

!!! note "📖 Story"
    “Good,” says Marta Petrivna. “How much will a loaf cost in Kharkiv in May? I need to plan the budget.” Anna notices that the price grows almost evenly and draws a straight line through the points.

**An everyday example.** The weather forecast “70% chance of rain tomorrow” does not promise rain. It says: “it rained on 70 of 100 similar days in the past”. You take an umbrella not because the forecaster knows for sure, but because the risk is worth it.

```python
import numpy as np

months = np.array([1, 2, 3, 4])
kharkiv = np.array([33.0, 35.0, 38.0, 41.0])   # loaf price, UAH

# a straight line through 4 points: price ≈ slope * month + intercept
slope, intercept = np.polyfit(months, kharkiv, deg=1)
print(f"Each month a loaf gets {slope:.2f} UAH more expensive on average")

may = slope * 5 + intercept
residuals = kharkiv - (slope * months + intercept)
print(f"Forecast for May: {may:.1f} UAH")
print(f"Typical model error on past data: ±{residuals.std():.2f} UAH")
```

```text
Each month a loaf gets 2.70 UAH more expensive on average
Forecast for May: 43.5 UAH
Typical model error on past data: ±0.27 UAH
```

The model says: **≈ 43.5 UAH**. But Anna honestly adds a warning: the model saw only 4 points and assumes that the trend will go on. If the bakery in Kharkiv gets repaired, the price may even fall. The error of ±0.27 UAH is the error on the **past**, and the future is always less certain.

#### 📌 The point

This is the level of modeling the future:

* finding patterns;
* building models;
* estimating probabilities.

#### ⚙️ Tools

* Machine Learning;
* statistical models;
* time series;
* regression (`np.polyfit` above is the simplest linear regression).

#### 🧠 Mental model: “a probabilistic crystal ball”

The ball does not show one future. It shows a fog of more and less likely options.

```mermaid
flowchart LR
    HistoricalData --> Model --> Prediction --> Probability
```

#### 📉 Typical results

- a customer will leave with a probability of 85%;
- demand will grow by 12%;
- flood risk = 0.67;
- a loaf in Kharkiv in May ≈ 43.5 UAH.

#### ⚠️ IMPORTANT

```text
Predictive ≠ certainty
```

A forecast is **not the truth but a probability**. An honest forecast always has a range or a probability and a list of assumptions (“if the trend goes on…”).

??? question "Check yourself"
    A model built on 4 points forecast 43.5 UAH. Why should you not forecast December with the same model?

    ??? success "Answer"
        The further from the data, the less reason to believe that the trend will not change. A line through 4 spring months knows nothing about the harvest, seasonality or exchange rate changes. A forecast 8 months ahead is not a model any more, it is a guess.

---

### ⚖️ 1.4. Prescriptive Analytics: "What should we do?"

**Key question:** *What should we do?*

!!! note "📖 Story"
    For May the fund has 50,000 UAH for bread. Families in the queue: Kyiv 300, Lviv 200, Kharkiv 600. Each family gets 2 loaves. There is not enough money for everyone. Marta Petrivna asks: “How do we split it?” Anna does not answer “as you like”. She calculates the options.

**An everyday example.** A navigator does not just show the map (description) and the traffic jam (diagnosis). It forecasts your travel time and **suggests a route**: “Go over the bridge, it is 12 minutes faster”. This is prescriptive analytics: the system compares options and advises an action, taking limits into account.

```python
import pandas as pd

budget = 50_000  # UAH for bread in May
plan = pd.DataFrame({
    "market": ["Kyiv", "Lviv", "Kharkiv"],
    "price_may": [36.0, 33.3, 43.5],   # forecast loaf price
    "families": [300, 200, 600],       # families in the queue
}).set_index("market")
plan["per_family"] = plan["price_may"] * 2   # 2 loaves per family


def allocate(order):
    """Hands out the budget to markets in the given order → {market: families}."""
    left, result = budget, {}
    for market in order:
        row = plan.loc[market]
        n = min(int(row["families"]), int(left // row["per_family"]))
        result[market] = n
        left -= n * row["per_family"]
    return result


a = allocate(plan.sort_values("per_family").index)   # cheapest first
b = allocate(["Kharkiv", "Kyiv", "Lviv"])             # biggest need first
print("A, most families:  ", a, "→ total", sum(a.values()))
print("B, Kharkiv first:  ", b, "→ total", sum(b.values()))
```

```text
A, most families:   {'Lviv': 200, 'Kyiv': 300, 'Kharkiv': 173} → total 673
B, Kharkiv first:   {'Kharkiv': 574, 'Kyiv': 0, 'Lviv': 0} → total 574
```

Here you can see that “what to do” depends on the **goal**. Option A feeds 99 more families. Option B covers the biggest need where prices grow fastest, but Kyiv and Lviv are left without bread. The code does not make the decision for Marta Petrivna. It shows the price of each choice, and this is exactly the strength of prescriptive analytics.

The Big Idea that Anna brings to the head of the fund:

> “If our goal is to feed as many families as possible, split A gives 673 families instead of 574. I suggest A, and we look for a separate donor for Kharkiv, where bread is getting more expensive fastest.”

#### 📌 The point

This is the highest level. The system does not only analyze, it **recommends an action** with the goal and the limits in mind (budget, time, people).

#### ⚙️ Tools

* optimization (linear programming, greedy algorithms like `allocate` above);
* simulation (Monte Carlo: “let's play through 10,000 possible Mays”);
* decision support systems;
* Reinforcement Learning.

#### 🧠 Mental model: “a menu of decisions”

```mermaid
flowchart TD
    Prediction --> Options
    Options --> Constraints
    Constraints --> Optimization
    Optimization --> Decision
```

#### 📉 A business example

Predictive analytics says: *if the price goes up 5%, sales go down 10%.*
Prescriptive analytics answers: *the best price increase is +3.2%: profit is at its maximum and the loss of customers is acceptable.*

#### 🔥 Where it lives

* AI systems;
* automatic decisions (pricing, logistics);
* recommender systems (“people who buy this also buy…”).

??? question "Check yourself"
    Why is there no single “correct” answer in the budget example?

    ??? success "Answer"
        Because the best choice depends on the goal: “as many families as possible” and “the biggest need first” are different goals. Prescriptive analytics optimizes for a given goal, and a person chooses the goal.

---

### 🔄 The full analytics pipeline

Marta Petrivna's one question, “Has bread become more expensive?”, took Anna through all four levels:

```mermaid
flowchart LR
    What --> Why --> WhatNext --> WhatToDo
```

| Level        | Question           | Result      | In our story |
| ------------ | ------------------ | ----------- | ------------ |
| Descriptive  | What happened      | Data        | +10.6% in 4 months |
| Diagnostic   | Why                | Causes      | 76% of the growth is Kharkiv |
| Predictive   | What will happen   | Probability | May ≈ 43.5 UAH |
| Prescriptive | What should we do  | Decision    | split A: 673 families |

---

### 🧠 THE MAIN INSIGHT

```text
Analytics = evolution from observation → to action
```

You do not just analyze data. You build a chain that ends in an action:

```mermaid
flowchart TD
    Data --> Insight --> Prediction --> Decision --> Action
```

---

## 2. The main idea of analysis: "Find the structure"

The basic idea of data science:

```text
Data = Information + Noise
```

**An everyday example.** You are at a railway station, trying to hear the announcement about your train. The announcer's voice is information. The hum of the crowd, the clatter of wheels and the music from a café are noise. To hear the announcement, your brain has to “filter out” everything extra. An analyst does the same with numbers.

#### 🧠 Architecture model

```mermaid
flowchart LR
    Data --> Noise
    Data --> Information
    Information --> Pattern
    Pattern --> Insight
```

Raw data by itself is not useful information. It is a “storage” where the real information is hidden in a fog of random noise. **The main task of an analyst** is to filter out the noise and find the signal.

#### 🔍 Data ≠ information

Raw data is:

* a shapeless stream of numbers;
* the result of a system's work;
* a “shadow” of a real process.

The price of a loaf in Taras's table is the shadow of a whole system: the harvest, the hryvnia exchange rate, the work of bakeries, logistics, the war. We see the shadow, but we want to understand the object that casts it.

```text
Data is not knowledge
Data is a carrier of potential knowledge
```

#### 🧬 Extended model

```mermaid
flowchart TD
    Reality[Reality / Process] --> Data[Data]
    Data --> Noise[Noise]
    Data --> Signal[Signal]
    Signal --> Pattern[Pattern]
    Pattern --> Model[Model]
    Model --> Insight[Insight]
    Insight --> Decision[Decision]
```

Next we will go through this scheme step by step.

---

### ⚖️ 2.1. The equation of reality: Data = Information + Noise

The main task is to pull **information** out of the noise. Not just any information, but **rich** information.

!!! note "📖 Story"
    At the end of the week the fund's accountant happily reports: “The average donation is over six thousand hryvnias!” Marta Petrivna is already planning to expand. Anna checks the number.

```python
import pandas as pd

# the fund's donations for a week, UAH
donations = pd.Series([200, 150, 300, 250, 100, 200, 180, 50_000])
print(f"Mean donation:   {donations.mean():,.0f} UAH")
print(f"Median:          {donations.median():,.0f} UAH")
print(f"Share of the largest donation in the total: {donations.max() / donations.sum():.0%}")
```

```text
Mean donation:   6,422 UAH
Median:          200 UAH
Share of the largest donation in the total: 97%
```

Seven people gave 100–300 UAH, and one company gave 50,000. The average of 6,422 UAH is formally correct, but it **does not describe any real donor**. A typical donation is 200 UAH (the median), and 97% of the money came from one donor. This is a completely different story: the fund depends on one company, and that is a risk.

#### ❌ Poor Information

* averages without context;
* general metrics without structure;
* “interesting, but useless”.

Example: *the average income = $1,000.* Without the distribution this means nothing. Maybe everyone earns about 1,000, or maybe nine people earn 100 each and one earns 9,100.

#### ✅ Rich Information

* actionable: it is clear what to do with it;
* explains the system;
* lets you make decisions.

Here is how Anna turns the poor information “we spent 90 thousand UAH on food” into rich information:

```python
spend = pd.DataFrame({
    "commodity": ["Rye bread", "Buckwheat", "Oil", "Milk", "Sugar"],
    "uah": [41_000, 28_000, 12_000, 6_000, 3_000],
})
spend["share"] = spend["uah"] / spend["uah"].sum()
spend["cum_share"] = spend["share"].cumsum()
print(spend.round(2))
```

```text
   commodity    uah  share  cum_share
0  Rye bread  41000   0.46       0.46
1  Buckwheat  28000   0.31       0.77
2        Oil  12000   0.13       0.90
3       Milk   6000   0.07       0.97
4      Sugar   3000   0.03       1.00
```

Now you can see the action: **bread and buckwheat are 77% of the spending**. If the fund negotiates a discount with a bakery and one grain supplier, the savings will be noticeable. Bargaining over sugar makes almost no sense.

#### 🧠 Architecture principle

```text
Not all information = insight
```

An insight is information after which someone does something differently.

??? question "Check yourself"
    “The average age of the fund's volunteers is 34.” Is this rich or poor information? What do you need to add to make it actionable?

    ??? success "Answer"
        Poor: we do not know whether half of them are students and half are pensioners, or all of them are in their thirties. We need the distribution (age groups) and a link to a task. For example: “volunteers under 25 leave after 2 months, so training newcomers pays off only after the 3rd month”.

---

### 🧹 2.2. Filtering out noise (Signal Extraction)

Noise is:

* randomness;
* measurement errors;
* irrelevant fluctuations.

!!! note "📖 Story"
    Taras has started collecting the loaf price **every day**. Anna draws a chart, and it looks like a heart monitor: +3 UAH, −4 UAH, +2 UAH. Marta Petrivna asks: “So is it getting more expensive or not?” The raw numbers do not show it.

**An everyday example.** You weigh yourself every morning. Today 70.8 kg, tomorrow 69.9, the day after 71.2. Your weight jumps because of water, food and sleep, so a single weighing tells you almost nothing. But the weekly average honestly shows whether you are losing weight.

Let's model this: the real trend (signal) is a slow rise from 33 to 39 UAH over 60 days, and the daily jumps (noise) are random.

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
days = pd.date_range("2024-01-01", periods=60, freq="D")
trend = np.linspace(33, 39, 60)              # signal: a slow price rise
noise = rng.normal(0, 1.5, 60)               # noise: random fluctuations
bread = pd.Series(trend + noise, index=days).round(1)

smooth = bread.rolling(window=7).mean()      # 7-day moving average
print("Raw prices, first 7 days:", bread.iloc[:7].tolist())
print(f"Raw: largest one-day jump      = {bread.diff().abs().max():.1f} UAH")
print(f"Smoothed: largest one-day jump = {smooth.diff().abs().max():.1f} UAH")
print("\nWeekly picture (average per week):")
print(bread.resample("W").mean().round(1).head(8).to_string())
```

```text
Raw prices, first 7 days: [33.5, 31.5, 34.3, 34.7, 30.5, 31.6, 33.8]
Raw: largest one-day jump      = 4.2 UAH
Smoothed: largest one-day jump = 0.7 UAH

Weekly picture (average per week):
2024-01-07    32.8
2024-01-14    34.4
2024-01-21    34.7
2024-01-28    35.5
2024-02-04    36.6
2024-02-11    37.1
2024-02-18    37.9
2024-02-25    37.9
Freq: W-SUN
```

In the raw data of the first week the price “fell” from 34.7 to 30.5 UAH, and that was only noise. After smoothing (`rolling`) and weekly aggregation (`resample`) the trend is visible at once: **about +0.7 UAH every week**. Anna will show Marta Petrivna the weekly series, not the daily one (remember: explanatory, not exploratory).

#### 🧠 How noise is removed

```mermaid
flowchart LR
    RawData --> Aggregation
    RawData --> Filtering
    RawData --> Transformation
    Aggregation --> Signal
    Filtering --> Signal
    Transformation --> Signal
```

#### ⚙️ Main tools

* aggregation (`mean`, `median`): squeezes many points into one;
* filtering: removes clearly wrong values;
* smoothing (`rolling(...).mean()`): damps short fluctuations;
* feature engineering: creates new features where the signal is easier to see (for example, “price compared with last month”).

#### 📉 An example (important)

Hourly stock prices are chaos and noise. In daily prices you can already see the trend. The loaf is the same: the daily series “jumps”, the weekly one grows.

#### 🧠 Conclusion

```text
Noise = short-term randomness
Signal = long-term regularity
```

??? question "Check yourself"
    What happens to the chart if you take `rolling(window=30)` instead of `rolling(window=7)`? Why is this not always better?

    ??? success "Answer"
        The line becomes even smoother, but it starts to lag: a sharp real price jump (for example, after a bakery closes) will show up on the chart only a few weeks later, and it will be “smeared out”. A bigger window means less noise but a slower reaction to the signal.

---

### 🔗 2.3. A pattern as a reflection of the system

A pattern is not just a trend. It is the **structure of a system** that shows through the data.

!!! note "📖 Story"
    The volunteers complain: “Monday is always a rush”. Marta Petrivna answers: “You are imagining it”. Anna takes the queue log for 4 weeks and checks whether it is a pattern or just an impression.

**An everyday example.** You notice that the metro is packed at 8:30 and empty at 10:30, every day. This is not chance but a pattern, because there is a system behind it: the working day starts at 9:00.

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
days = pd.date_range("2024-03-04", periods=28, freq="D")    # 4 weeks, starting on Monday
base = np.where(days.dayofweek == 0, 140, 100)             # more people on Monday
queue = pd.Series(base + rng.integers(-15, 16, 28), index=days)

print("First week:", queue.iloc[:7].tolist())
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
by_weekday = queue.groupby(queue.index.dayofweek).mean().round(0)
by_weekday.index = names
print("\nAverage queue by day of the week:")
print(by_weekday.to_string())
```

```text
First week: [154, 104, 106, 112, 102, 109, 110]

Average queue by day of the week:
Mon    140.0
Tue     99.0
Wed     96.0
Thu    105.0
Fri     98.0
Sat    109.0
Sun    101.0
```

In the output, the first line is the first week, and below it is the average queue by day of the week.

The volunteers were right: on Monday there are **40% more** people, and this repeats four weeks in a row. A single day could be chance, but four Mondays in a row are already structure. Maybe people wait out the weekend, or payments arrive on Monday. The pattern tells you where to look for the cause.

#### 🧠 Definition

A pattern is:

* repetition (every Monday);
* dependence (more people → a longer queue → more boxes needed);
* a structure of relationships.

#### 🧬 Architecture model

```mermaid
flowchart TD
    Variables --> Relationships --> Structure --> Pattern
```

#### 📊 Types of patterns

* **trend**: a loaf gets about 0.7 UAH more expensive every week (section 2.2);
* **seasonality**: the Monday queue (above);
* **correlation**: the bread price follows the flour price;
* **clusters**: groups of markets that behave alike (near the front line and far from it);
* **distribution shape**: like the donations in section 2.1.

#### 📉 Example: a skewed distribution

The donations from section 2.1 have a **skewed distribution**: most values are small and a few are huge. This is also a pattern, and it says something important about the system: the fund relies on a few big donors. That is why the mean lies there and the median does not.

#### 🧠 Key idea

```text
Pattern = compressed knowledge about a system
```

Instead of 28 numbers from the queue log, it is enough to remember one sentence: “on Monday there are 40% more people”.

??? question "Check yourself"
    On the first Monday 154 people came, and on the first Wednesday 106. Can you already speak of a “Monday pattern” after the first week?

    ??? success "Answer"
        No, one week could be random (noise). A pattern is confirmed by repetition: here all 4 Mondays are higher than the other days. The more repetitions, the more certain you are.

---

### 🔍 2.4. Pattern → Model

Once you have found a pattern, you can **formalize** it: write it as a formula.

!!! note "📖 Story"
    “A loaf gets about 0.7 UAH more expensive per week” is a pattern said in words. Anna wants a formula that she can put into the budget. She takes the 60 daily prices from section 2.2, the same “noisy” ones, and draws a straight line through them.

**An everyday example.** A taxi calculates the fare with the formula “50 UAH to get in + 15 UAH per km”. Nobody writes the price of every trip into a table, because the formula (model) has **compressed** thousands of trips into two numbers.

```python
import numpy as np

rng = np.random.default_rng(42)
day = np.arange(60)
bread = np.round(np.linspace(33, 39, 60) + rng.normal(0, 1.5, 60), 1)

slope, intercept = np.polyfit(day, bread, deg=1)
print(f"Model: price ≈ {intercept:.1f} + {slope:.3f} × day")
print(f"That is ≈ +{slope * 30:.1f} UAH per month")
print(f"Real (hidden) trend: +{6 / 59 * 30:.1f} UAH per month")

for d in (60, 90):
    print(f"Forecast for day {d}: {intercept + slope * d:.1f} UAH")
```

```text
Model: price ≈ 32.9 + 0.107 × day
That is ≈ +3.2 UAH per month
Real (hidden) trend: +3.1 UAH per month
Forecast for day 60: 39.4 UAH
Forecast for day 90: 42.6 UAH
```

Here we know the “truth” because we set it ourselves: a trend of +3.1 UAH per month. The model saw only the noisy points and found +3.2. **The noise did not stop it from finding the signal**, because the model looks at all 60 points together, not at single jumps.

#### 🧠 The step

```mermaid
flowchart LR
    Pattern --> MathematicalModel
```

#### 📌 What a model gives you

* you have **described** the system (two numbers instead of 60);
* you can **reproduce** it (put in any day);
* you can **predict** it (day 90).

#### ⚠️ And what it forgets

A model is a simplification. A straight line knows nothing about seasonality, the exchange rate or changes in the set of markets. Every model has **limits of use**, and an honest analyst says them out loud: “it works while the trend is steady; 1–2 months ahead”. You will see the chain “Pattern → Model → Limits” in the lesson too: a simple average over markets is also a model, and it has its limits.

??? question "Check yourself"
    Why did the model find +3.2 instead of exactly +3.1?

    ??? success "Answer"
        Because of the noise: 60 random fluctuations “tilted” the line a little. The more points and the less noise, the closer the estimate is to the real trend.

---

### 🔮 2.5. From structure to forecast

Structure is the basis of a forecast.

```mermaid
flowchart LR
    Pattern --> Model --> Prediction
```

If you know:

* how the system behaves (a loaf gets more expensive evenly);
* how the variables are related (Monday → more people),

then you can predict:

* the reaction of the system (on Monday you need 40% more boxes);
* future values (in a month ≈ 42.6 UAH).

**An everyday example.** An experienced coffee seller knows: at 8:00 there is a queue, at 14:00 it is quiet, and on rainy days hot chocolate sales go up. She does not see the future, she just knows the structure of the system. So she gets the milk ready in advance.

!!! note "📖 Story"
    Anna combines the two patterns she found. “Marta Petrivna, next month a loaf will cost ≈ 42–43 UAH, and on Mondays there are 40% more people. I suggest planning the budget at 43 UAH and putting three volunteers on Mondays instead of two.” This is not a table any more, it is a plan.

---

### 🧠 2.6. Visualization as a tool for finding structure

The problem: patterns are hidden in tables. The human eye is bad at seeing a trend in a column of numbers and great at seeing it in a line.

```mermaid
flowchart LR
    Table --> Visualization --> Pattern
```

#### 📌 Why it works

* the brain sees structure in pictures better than in numbers;
* a chart compresses data: hundreds of numbers become one shape.

#### 🎨 How SWD advises you to show what you found

For **exploring**, build fast and build a lot: beauty does not matter. For **explaining** to Marta Petrivna, make one chart with:

1. **a takeaway title** instead of a description: not “Bread prices by market” but “In Kharkiv a loaf went up by 8 UAH, 5 times faster than in Kyiv”;
2. **one accent color** for the main thing, and everything else gray. Color is a preattentive attribute: the eye notices it before you even start reading;
3. **nothing extra**: no frame and no legend that makes the eye jump back and forth. The labels are right next to the lines.

```python
import matplotlib.pyplot as plt
import pandas as pd

prices = pd.DataFrame({
    "month": ["Jan", "Feb", "Mar", "Apr"] * 3,
    "market": ["Kyiv"] * 4 + ["Lviv"] * 4 + ["Kharkiv"] * 4,
    "price": [34.0, 34.5, 35.0, 35.5, 32.0, 32.0, 32.5, 33.0, 33.0, 35.0, 38.0, 41.0],
})

fig, ax = plt.subplots(figsize=(7, 4))
for market, part in prices.groupby("market"):
    accent = market == "Kharkiv"
    ax.plot(part["month"], part["price"],
            color="tab:red" if accent else "lightgray",   # one accent, the rest is context
            linewidth=3 if accent else 1.5)
    ax.text(3.1, part["price"].iloc[-1], market,
            color="tab:red" if accent else "gray", va="center")

ax.set_title("In Kharkiv a loaf went up by 8 UAH, 5 times faster than in Kyiv",
             loc="left")
ax.spines[["top", "right"]].set_visible(False)              # remove the clutter
ax.set_ylabel("UAH per loaf")
plt.show()
```

The chart has two gray, almost flat lines (Kyiv, Lviv) and one red line that goes steeply up (Kharkiv). Marta Petrivna will read the title, see the red line and get the conclusion in 5 seconds, without studying the axes.

??? question "Check yourself"
    Why are the city labels at the ends of the lines and not in a legend?

    ??? success "Answer"
        With a legend the eye has to jump “color in the legend → line → back”. A label next to the line removes this work. This is the SWD principle of removing clutter.

---

### ⚠️ 2.7. Anomalies: noise or signal?

Not everything that looks like noise is noise.

!!! note "📖 Story"
    Taras has sent the May prices. Anna notices three strange values at once: a loaf for 0 UAH in Kharkiv, for 9,999 UAH in Odesa, and for 52 UAH in Kharkiv on May 20. Delete everything suspicious? Anna decides to find them first and then deal with each one separately.

**An everyday example.** The bank blocks your card: “Suspicious operation: 15,000 UAH at 3 a.m.”. Maybe it is a fraudster (a critical signal). Or maybe you really bought tickets for a night flight (a new normal behavior). The bank does not delete the operation, it **checks** it.

```python
import pandas as pd

raw = pd.DataFrame({
    "market": ["Kyiv", "Lviv", "Kharkiv", "Odesa", "Dnipro", "Chernivtsi", "Kharkiv"],
    "date": ["2024-05-15"] * 6 + ["2024-05-20"],
    "price": [36.0, 33.5, 0.0, 9999.0, 35.0, 32.5, 52.0],
})

median = raw["price"].median()
raw["ratio"] = (raw["price"] / median).round(2)       # how many times the "typical" price
raw["suspicious"] = (raw["ratio"] < 0.5) | (raw["ratio"] > 1.3)
print(f"Median: {median} UAH")
print(raw)
```

```text
Median: 35.0 UAH
       market        date   price   ratio  suspicious
0        Kyiv  2024-05-15    36.0    1.03       False
1        Lviv  2024-05-15    33.5    0.96       False
2     Kharkiv  2024-05-15     0.0    0.00        True
3       Odesa  2024-05-15  9999.0  285.69        True
4      Dnipro  2024-05-15    35.0    1.00       False
5  Chernivtsi  2024-05-15    32.5    0.93       False
6     Kharkiv  2024-05-20    52.0    1.49        True
```

Note: Anna calculates the “typical” price with the **median**, because the value 9,999 itself would spoil the mean. Three rows are suspicious, but for different reasons:

* **0 UAH in Kharkiv** is an error: Taras explained that this is how he marked “not on sale”. The right thing is to replace it with a missing value (`NaN`), not with zero;
* **9,999 in Odesa** is an input error: a “placeholder” for when the price was not found out. Also `NaN`;
* **52 UAH in Kharkiv on May 20** is **not an error**. That week shelling damaged a bakery, and bread was brought in from the region. This is the most important row in the table: a critical signal because of which Marta Petrivna will change the truck's route.

If Anna had “cleaned” all three values with one filter, she would have thrown away exactly what analytics exists for.

#### 🧠 The options

* ❌ **an error**: fix it or mark it as missing;
* ❗ **a new pattern**: the system has changed, the model needs an update;
* 🚨 **a critical signal**: tell the decision makers urgently.

#### 📌 More examples

A sharp spike on a chart of website visits can be:

* a bug (the counter counted one visitor 1,000 times);
* an attack (a botnet);
* a new trend (you were mentioned in the news).

```text
First explain an anomaly, then decide, never the other way round
```

??? question "Check yourself"
    Why did Anna use the median, not the mean, to find anomalies?

    ??? success "Answer"
        The mean that includes 9,999 equals ≈ 1,455 UAH. Divide an ordinary 35 UAH by it and you get 0.02, far below the 0.5 threshold: **every** row would become suspicious, and the check would lose its point. The median (35 UAH) does not react to single outliers, so it stays an honest reference point.

---

### 🧠 2.8. The deepest level

```text
Data is a reflection of a system
A pattern is the structure of a system
An insight is understanding of a system
```

Taras's prices reflect the system “bread in Ukraine”. The Monday queue is part of the structure of the system “our fund”. And the understanding “the fund depends on one donor and one bakery in Kharkiv” is an insight you can already act on.

---

### 🔥 Summary of sections 1–2

```mermaid
flowchart TD
    Data --> Signal
    Signal --> Pattern
    Pattern --> Model
    Model --> Insight
    Insight --> Prediction
    Prediction --> Decision
```

```text
Finding structure = turning chaos into a predictable system
```

What Anna took away from her first week at “Bread Basket”:

1. One question (“Has bread become more expensive?”) has four levels of answers: what, why, what will happen, what to do.
2. The mean can lie (the donations); always look at the distribution before you use it.
3. Aggregation and smoothing damp the noise, and the signal shows through repetition.
4. Do not delete an anomaly blindly: it may be the most important row in the table.
5. Show your audience the conclusion, not the process: a one-sentence Big Idea and one chart with a takeaway title.

### 🚀 How an analyst thinks

Not “what does the chart show”, but:

```text
Which system produced this data?
What is its structure?
How will it change?
What to do about it, and who to tell in one sentence?
```

___

##  3. The main patterns of data analysis

!!! note "📖 Story"
    Anna spent her first week at the fund among tables. Every day Taras sent new CSV files with market prices, and every morning Marta Petrivna asked one short question. How much is bread? Where is it more expensive? Are prices going up? Why is Kharkiv different? By Friday Anna noticed that all the questions come down to a few techniques. There are eight of them, and the rest of this chapter covers them one by one.

| Pattern | Marta Petrivna's question | Typical pandas tool |
|---|---|---|
| Aggregation | “How much does bread cost on average?” | `mean`, `median`, `sum`, `agg` |
| Filtering | “And only Kyiv and only this year?” | `df[condition]`, `query` |
| Grouping | “What about each city?” | `groupby` |
| Comparison | “Where is it more expensive, and by how much?” | difference, %, `pct_change` |
| Time Analysis | “Are prices rising?” | `resample`, `rolling` |
| Spatial Analysis | “Where on the map is the problem?” | market coordinates, regions |
| Relationship Analysis | “Do prices follow the dollar rate?” | `corr`, scatter |
| Distribution Analysis | “Which prices are typical and which are odd?” | `describe`, histogram, boxplot |

```mermaid
flowchart TD
    Aggregation
    Filtering
    Grouping
    Comparison
    Time
    Spatial
    Relationship
    Distribution
```

The patterns rarely come one at a time. A typical question, “where did bread go up the most in a year?”, is Filtering (bread, year), Grouping (by city), Aggregation (average price) and Comparison (before → after) in one chain.

---

### 📊 3.1. Aggregation

!!! note "📖 Story"
    Monday, 9:00. Marta Petrivna comes in with a coffee: “Anna, how much does rye bread cost now? One number, I need it for a meeting with donors”. Anna has a table for six markets. Marta does not need six numbers. She needs one, and it must not mislead her.

Aggregation is **compressing many rows into one number (or a few numbers)**. Thousands of prices turn into one metric.

**A simple example without code.** A teacher does not read all 40 grades of a child for the term to the parents. The teacher says “the average grade is 10”, and that is aggregation. It is fine if the grades are even. It is bad if thirty twelves and ten twos hide behind it.

```mermaid
flowchart LR
    RawData[Thousands of rows] --> Aggregation
    Aggregation --> Metric[1 number]
```

Anna's first attempt:

```python
import pandas as pd

bread = pd.DataFrame({
    "market": ["Kyiv", "Lviv", "Kharkiv", "Odesa", "Dnipro", "Chernivtsi"],
    "commodity": "Rye bread",
    "price": [42.0, 38.5, 36.0, 40.0, 37.5, 35.0],
})

print("Records:        ", bread["price"].count())
print("Mean price:     ", round(bread["price"].mean(), 2))
print("Median:         ", bread["price"].median())
print("Min/max:        ", bread["price"].min(), "/", bread["price"].max())
```

```text
Records:         6
Mean price:      38.17
Median:          38.0
Min/max:         35.0 / 42.0
```

Here the mean and the median are almost the same: the prices are close to each other and there are no anomalies. Anna writes to Marta: “Rye bread is about 38 UAH, from 35 in Chernivtsi to 42 in Kyiv”.

Note: `count()` is also an aggregation. Before you trust an average, find out from how many values it was calculated. A mean of two records and a mean of two thousand are numbers of different reliability.

#### 🔍 The link with the idea “data = signal + noise”

```mermaid
flowchart LR
    Data --> Noise
    Data --> Signal
    Aggregation --> Signal
```

When many values are combined into one, the random fluctuations of single records partly cancel each other. Aggregation damps the noise, strengthens the signal and shows the structure. But there is a price: aggregation **throws away details**. So it is important to choose the right way to compress.

??? question "Check yourself"
    Why is it useful to show `count()` next to the mean?

    ??? success "Answer"
        Because a mean of a few records is very unstable. One random price will move it a lot. `count()` shows how much you can trust the number.

---

#### ⚖️ Mean: the center of mass

!!! note "📖 Story"
    Tuesday. Taras sends an updated table. Anna runs the same code and sees that the average bread price is **672 UAH**. She is already typing “disaster!” to Marta, but stops. Bread for 672 hryvnias? Something is wrong.

```python
import pandas as pd

prices = pd.Series([38.5, 36.0, 40.0, 37.5, 35.0, 3850.0],
                   index=["Kyiv", "Lviv", "Kharkiv", "Odesa", "Dnipro", "Chernivtsi"])

print("Mean:  ", round(prices.mean(), 2))
print("Median:", prices.median())
```

```text
Mean:   672.83
Median: 38.0
```

In Chernivtsi Taras missed the decimal point: instead of `38.50` he wrote `3850`. One wrong value out of six raised the mean almost 18 times. The median did not even “notice” it.

```text
Mean = sum of all values / count
```

**Mental model: “the center of mass”.** Picture a seesaw with weights (the values) on it. The mean is the point where the board balances. One very heavy weight far at the edge will pull this point towards itself. The mean uses **all** values, even anomalies, so it is **sensitive to outliers**.

**An everyday example.** In a company nine employees get 20 thousand UAH each, and the director gets 1 million. “The average salary in the company is 118 thousand.” Formally this is true, but not a single employee sees that money.

```text
Mean = sensitive to outliers
```

??? question "Check yourself"
    In the list `[10, 12, 11, 9, 1000]` the mean is 208. Which value is “to blame”, and what will you check first?

    ??? success "Answer"
        `1000` is to blame. First find out whether it is a recording error (like Taras's decimal point) or a real event. That decides whether you remove the value or investigate it.

---

#### 🔧 Advanced variations of the mean

##### Trimmed Mean

The idea is simple: sort the values, drop a certain share of the smallest and the largest ones, and calculate the mean of the rest. This is how gymnastics routines are scored: the highest and the lowest judge's scores are dropped, so that one biased judge does not decide who gets the medal.

```mermaid
flowchart LR
    Sort --> CutOutliers --> Mean
```

```python
from scipy import stats
import pandas as pd

prices = pd.Series([38.5, 36.0, 40.0, 37.5, 35.0, 3850.0])

trimmed = stats.trim_mean(prices, proportiontocut=0.2)  # 20% from each end
print("Ordinary mean:", round(prices.mean(), 2))
print("Trimmed (20%):", round(trimmed, 2))
print("Median:       ", prices.median())
```

```text
Ordinary mean: 672.83
Trimmed (20%): 38.0
Median:        38.0
```

20% of six values is one value from each end. `35.0` and `3850.0` were dropped, and the mean of the rest is 38.0. A trimmed mean is a **robust estimate**: it is still a “mean”, but single anomalies no longer control it. A typical share is 5–10% from each side. It is 20% here only because there are few values.

##### Weighted Mean

!!! note "📖 Story"
    At the end of the month Marta Petrivna asks a different question: “How much did we pay **on average** for a loaf?” The fund bought 900 loaves in Kyiv at 42 UAH and only 100 in Chernivtsi at 35 UAH.

```text
Mean = Σ(x * weight) / Σ(weight)
```

```python
import pandas as pd

sales = pd.DataFrame({
    "market": ["Kyiv", "Chernivtsi"],
    "price":  [42.0, 35.0],     # loaf price
    "loaves": [900, 100],       # how many loaves the fund bought
})

simple = sales["price"].mean()
weighted = (sales["price"] * sales["loaves"]).sum() / sales["loaves"].sum()

print("Simple mean:  ", simple)
print("Weighted mean:", weighted)
```

```text
Simple mean:   38.5
Weighted mean: 41.3
```

The simple mean answers the question “what is the typical price at the markets?”. The weighted mean answers “how much did we really pay for one loaf?”. Both numbers are correct, but they answer **different questions**. This is why SWD advises starting with context: first find out what exactly the audience wants to know, then choose the formula.

Where else you need weights:

* data of different importance (a big market counts more than a small one);
* sources of different accuracy: an accurate sensor A gets a weight of 0.8, a noisy sensor B gets 0.2;
* data imbalance: many records of one kind and few of another.

```text
Mean ≠ one formula
Mean = a class of models
```

??? question "Check yourself"
    A student got 12 for a test (weight 3) and 6 for a short assignment (weight 1). What is the simple mean, and what is the weighted one?

    ??? success "Answer"
        Simple: (12 + 6) / 2 = 9. Weighted: (12·3 + 6·1) / (3 + 1) = 42 / 4 = 10.5.

---

#### ⚖️ Median: the center of order

The median is the **50th percentile**: the value in the middle when all values are lined up from smallest to largest. Half of the values are smaller than the median, and half are larger.

**Mental model: “position, not size”.** Line up six markets by bread price and look at the middle of the row. If Chernivtsi has 3850 instead of 38.50, Chernivtsi simply moves to the end of the row. The middle does not move because of that.

```text
[10, 12, 11, 9, 1000]  →  sort  →  [9, 10, 11, 12, 1000]

Median = 11 ✅
```

The median works because it **ignores the magnitude of outliers**: it only matters that a value is “somewhere at the top”, not how far.

```text
Median = a robust metric
```

**When to use the median:**

* skewed data with a long “tail” on one side;
* data with outliers;
* incomes and salaries (that same millionaire director);
* prices (a few luxury shops should not make your bread “more expensive”).

**On real data.** Rye bread at WFP markets in 2025 (the file `data/wfp_food_prices_ukr.csv`):

```python
import pandas as pd

df = pd.read_csv("data/wfp_food_prices_ukr.csv", parse_dates=["date"])
bread = df[(df["commodity"] == "Bread (rye)")
           & (df["pricetype"] == "Retail")
           & (df["market"] != "National Average")
           & (df["date"].dt.year == 2025)]

print("Records:", bread["price"].count())
print(bread["price"].agg(["mean", "median", "min", "max"]).round(2))
```

```text
Records: 68
mean      49.51
median    48.12
min       36.38
max       82.40
Name: price, dtype: float64
```

The mean is a little higher than the median. This hints that there is a “tail” of higher prices at the top: the maximum of 82.40 pulls the mean up. When `mean > median`, the distribution is usually skewed to the right. More in section 3.8, Distribution Analysis.

??? question "Check yourself"
    Marta Petrivna wants to know the “typical” rent for a warehouse, and among the offers there is a luxury one at 10× the market price. Mean or median?

    ??? success "Answer"
        Median. One luxury offer will push the mean up, but will hardly affect the median.

---

#### 📊 Mode: the most frequent value

The mode is the **most common value**. It is the only “central” metric that works with categories: you cannot calculate the mean of product names, but you can find the most frequent name.

```mermaid
flowchart LR
    Data --> Frequency --> MaxCount --> Mode
```

!!! note "📖 Story"
    The fund's hotline records what people ask for most. Marta asks: “What should go into the box first?”

```python
import pandas as pd

requests = pd.Series(["Buckwheat", "Rye bread", "Oil", "Buckwheat",
                      "Milk", "Buckwheat", "Rye bread"])

print("Mode:", requests.mode().tolist())
print(requests.value_counts())
```

```text
Mode: ['Buckwheat']
Buckwheat    3
Rye bread    2
Oil          1
Milk         1
Name: count, dtype: int64
```

`mode()` returns a Series, not one number, because there can be several most frequent values (several modes). `value_counts()` gives the full picture of frequencies and is often more useful than the mode itself.

Where the mode fits: categorical data (products, cities), classes (type of request), events (the most common reason for a refusal).

```text
["A", "A", "B", "C"] → Mode = A
```

---

#### ⚖️ Sum: the total volume

A sum is a **cumulative signal**. It answers the question “how much in total?”: money for a month, tons of cargo, the number of boxes handed out.

```python
import pandas as pd

deliveries = pd.DataFrame({
    "market": ["Kyiv", "Kyiv", "Lviv", "Kharkiv", "Kharkiv", "Kharkiv"],
    "boxes":  [120, 80, 60, 150, 90, 110],
})

print("Total boxes:    ", deliveries["boxes"].sum())
print("Number of trips:", deliveries["boxes"].count())
print("Boxes by city:")
print(deliveries.groupby("market")["boxes"].sum())
```

```text
Total boxes:     610
Number of trips: 6
Boxes by city:
market
Kharkiv    350
Kyiv       200
Lviv        60
Name: boxes, dtype: int64
```

Used for: finance (spending, budget), volumes (tons, boxes), flows (people, cargo).

**Limit: a sum depends on scale.** Kharkiv got the most boxes, but maybe there are simply more people there. For a fair comparison the sum must be normalized: boxes per 1,000 residents, per trip, per day. More about this in section 3.4, Comparison.

??? question "Check yourself"
    What does `count()` return for the `boxes` column, and what does `sum()` return?

    ??? success "Answer"
        `count()` is the number of non-empty records (6 trips), `sum()` is the sum of the values (610 boxes).

---

#### ⚠️ A CRITICAL ANTI-PATTERN

##### ❌ Mixing units

!!! note "📖 Story"
    Anna calculates the average price of buckwheat and gets 40 UAH per kilogram. Strange, because at every market buckwheat costs more than 55. It turns out that Taras recorded one market in **hryvnias per gram**.

```python
import pandas as pd

raw = pd.DataFrame({
    "commodity": ["Buckwheat", "Buckwheat", "Buckwheat"],
    "unit":      ["KG", "KG", "G"],
    "price":     [62.0, 58.0, 0.06],   # Taras recorded one price per gram
})
print("Mean 'as is':", round(raw["price"].mean(), 2))

per_kg = raw["price"].where(raw["unit"] == "KG", raw["price"] * 1000)
print("Prices per kg:", per_kg.tolist())
print("Mean per kg:  ", round(per_kg.mean(), 2))
```

```text
Mean 'as is': 40.02
Prices per kg: [62.0, 58.0, 60.0]
Mean per kg:   60.0
```

The code raised no error, because pandas does not know that the numbers are in different units. The error is visible only because Anna **knows the subject**: buckwheat at 40 UAH/kg looks suspicious.

```text
meters + kilograms = ❌
day + month = ❌
UAH per kg + UAH per gram = ❌
```

```mermaid
flowchart TD
    MixedData --> BrokenAggregation --> WrongInsight
```

Why this breaks the analysis:

* different units (kg and gram, hryvnia and dollar);
* different granularity (day and month);
* different context (retail and wholesale price).

In the real WFP data this is not theory. The `unit` column has `KG`, `L`, `Loaf`, `500 G`, `10 pcs`. Before any `mean()`, filter or convert to one unit.

```text
Normalize → Aggregate
```

---

#### 📊 Granularity

Granularity is the **level of detail of the data**: hour, day, week, month. You can aggregate only values of **the same level**.

```text
Aggregation works only at one level
```

!!! note "📖 Story"
    Marta asks: “How many boxes do we hand out per week?” Anna takes the weekly totals and calculates the mean. But today is Wednesday, and the fourth week is not over yet.

```python
import pandas as pd

weeks = pd.DataFrame({
    "week":  ["week 1", "week 2", "week 3", "week 4"],
    "days":  [7, 7, 7, 3],          # the last week is not over yet
    "boxes": [700, 735, 714, 318],
})

print("Weekly mean 'as is':", weeks["boxes"].mean())
weeks["per_day"] = weeks["boxes"] / weeks["days"]
print(weeks)
print("Mean per day:", round(weeks["boxes"].sum() / weeks["days"].sum(), 1))
```

```text
Weekly mean 'as is': 616.75
     week  days  boxes  per_day
0  week 1     7    700    100.0
1  week 2     7    735    105.0
2  week 3     7    714    102.0
3  week 4     3    318    106.0
Mean per day: 102.8
```

“616 boxes per week” sounds like a decline. In fact the fourth week is **the most productive one** (106 per day), it is just not complete. The same trap is comparing a calendar week (7 days) with a working week (5 days), or February with March. The solution is to bring everything to a common unit (per day) and only then aggregate.

??? question "Check yourself"
    A shop compares its revenue for February and March and sees that March is 10% better. What should you check before you celebrate?

    ??? success "Answer"
        The number of days (28 against 31, a difference of ≈ 11%). Compare the revenue **per day**.

---

#### 🧠 Aggregation as a signal extractor

```mermaid
flowchart LR
    RawData --> Noise
    RawData --> Aggregation --> Signal
```

!!! note "📖 Story"
    The fund's hotline writes a log of every call. Anna looks at the hourly data and understands nothing: 4, 1, 4, 3, 5, 1, 0, 5… Chaos. But Marta feels that there are more and more calls. Is that true?

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
hours = pd.date_range("2024-03-01", periods=24 * 14, freq="h")
rate = np.linspace(3, 6, len(hours))               # demand grows slowly
calls = pd.Series(rng.poisson(rate), index=hours)  # hourly calls: chaos

print("Hourly, first 8 hours:", calls.head(8).tolist())
daily = calls.resample("D").sum()
print("Calls per day:", daily.tolist())
```

```text
Hourly, first 8 hours: [4, 1, 4, 3, 5, 1, 0, 5]
Calls per day: [73, 76, 88, 92, 109, 90, 96, 91, 109, 135, 132, 141, 122, 118]
```

Hour by hour we see only noise. But as soon as Anna added up the calls by day, a trend appeared: from ~75 a day at the start to ~120–140 at the end. Aggregation damped the random fluctuations and showed the structure.

Now Anna has a Big Idea for Marta, one sentence with a point of view and a stake: **“In two weeks the calls to the hotline have almost doubled. We need one more operator, or people will not get through”**. This is not a number any more, but a conclusion you can take to a meeting.

---

#### 🔬 Aggregation → Pattern → Insight

```mermaid
flowchart TD
    Data --> Aggregation --> Pattern --> Insight
```

The chain from Anna's story:

1. **Data**: 336 hourly records of calls.
2. **Aggregation**: `resample("D").sum()`, 14 numbers.
3. **Pattern**: the calls keep growing steadily.
4. **Insight**: one more operator is needed.

```text
Without aggregation there is no pattern
Without a pattern there is no insight
```

---

#### 🧠 Summary

| Metric | What it shows | Sensitive to outliers? | When to use | pandas |
|---|---|---|---|---|
| Mean | center of mass | yes | symmetric data without anomalies | `mean()` |
| Trimmed mean | center without extreme values | slightly | there are a few suspicious values | `scipy.stats.trim_mean` |
| Weighted mean | center that takes weights into account | yes | records have different importance | `(x * w).sum() / w.sum()` |
| Median | middle of the row | no | incomes, prices, skewed data | `median()` |
| Mode | most frequent value | no | categories | `mode()`, `value_counts()` |
| Sum | total volume | yes | money, volumes, flows | `sum()` |
| Count | number of records | no | always, as a reliability check | `count()` |

Three rules before any aggregation:

1. **The same units:** first normalize (kg, UAH, per day), then aggregate.
2. **The same level of granularity:** do not mix full and incomplete periods.
3. **The right question:** “the typical price” (median), “how much we paid” (weighted mean) and “how much in total” (sum) are different questions.

An analyst does not think “I am calculating a mean”, but like this:

```text
I compress the system into a signal,
and I choose a way of compressing that does not mislead my audience.
```

### 🔍 3.2. Filtering

!!! note "📖 Story"
    On Monday Marta Petrivna comes to Anna with one question: "How much does bread cost in Kharkiv now? We are deciding whether to add flour to the Kharkiv parcels". Anna's table has thousands of rows: all cities, all products, all months. The answer is there, but it is lost among everything else. Anna does not need *more* data. She needs to see *only the right data*.

Aggregation squeezes thousands of rows into one number. Filtering does something else: **it decides which rows get into the analysis at all.** A filter isolates a subset of the data and cuts off the noise.

---

#### 🧠 What filtering really is

When you look for seaside photos on your phone, you do not scroll through three thousand pictures. You type "sea" into the search, and the gallery hides the rest. The photos have not gone anywhere. You just pointed the lens.

That is why filtering is **not just `WHERE` in SQL** or square brackets in pandas. It is:

```text
Lens / magnifier / microscope
```

```mermaid
flowchart LR
    RawData --> Filter
    Filter --> Subset
```

In pandas a filter has two steps. First we build a **mask**, a column of `True`/`False` for each row. Then we keep only the rows where it says `True`:

```python
import pandas as pd

prices = pd.DataFrame({
    "market":    ["Kyiv", "Kharkiv", "Lviv", "Kharkiv", "Odesa", "Kharkiv"],
    "commodity": ["Rye bread", "Rye bread", "Buckwheat", "Buckwheat", "Rye bread", "Milk"],
    "price":     [38.0, 34.5, 62.0, 58.0, 36.0, 41.0],
})

mask = (prices["market"] == "Kharkiv") & (prices["commodity"] == "Rye bread")
print("Mask (True = the row passes the filter):")
print(mask.tolist())
print()
print(prices[mask])
print(f"\nRows before: {len(prices)}, left: {mask.sum()}")
```

```text
Mask (True = the row passes the filter):
[False, True, False, False, False, False]

    market  commodity  price
1  Kharkiv  Rye bread   34.5

Rows before: 6, left: 1
```

Three Kharkiv rows passed the first condition, three bread rows passed the second one. Only one row passed both: the `&` operator means "this and that". We put each condition in brackets, because in Python `&` binds more tightly than `==`.

```text
Filtering = controlling what you see
```

??? question "Check yourself"
    How would you change the mask to get bread **in Kharkiv or in Odesa**?

    ??? success "Answer"
        `prices["market"].isin(["Kharkiv", "Odesa"]) & (prices["commodity"] == "Rye bread")`. This also works: `((prices["market"] == "Kharkiv") | (prices["market"] == "Odesa")) & ...`. Here `|` means "or".

---

#### ⚖️ Filtering as separating signal from noise

!!! note "📖 Story"
    Taras sent Anna a table with bread prices from volunteers: "Calculate the average, please". Anna presses Enter and sees **1690 hryvnias per loaf**. Should Marta sound the alarm? No. Anna opens the table: someone in Dnipro wrote `0` instead of "not on sale", in Chernivtsi `9999` meant "I don't know", Odesa is recorded twice, and Kharkiv has no price at all.

Real data is always **dirty** (errors), **mixed** (different products, different cities) and **redundant** (duplicates). There are two types of noise:

| Noise type | What it is | Example in Taras's table |
|---|---|---|
| 🔹 **Physical** | measurement errors, random fluctuations | price `0`, price `9999`, a missing value |
| 🔹 **Semantic** | irrelevant records, duplicates, objects you do not study | Odesa twice, buckwheat in a table about bread |

```mermaid
flowchart TD
    Data --> Noise
    Data --> Signal
    Filter --> Signal
```

```python
import pandas as pd

raw = pd.DataFrame({
    "market":    ["Kyiv", "Lviv", "Dnipro", "Odesa", "Odesa", "Chernivtsi", "Kharkiv"],
    "commodity": ["Rye bread"] * 7,
    "price":     [38.0, 36.5, 0.0, 35.0, 35.0, 9999.0, None],
})
print(f"Average price “as is”: {raw['price'].mean():.1f} UAH")

clean = (
    raw
    .drop_duplicates()                       # semantic noise: a repeated record
    .dropna(subset=["price"])                # a missing value
    .query("price > 0 and price < 500")      # physically impossible prices
)
print(f"Average price after the filter: {clean['price'].mean():.1f} UAH")
print(f"Rows: {len(raw)} → {len(clean)}")
```

```text
Average price “as is”: 1690.6 UAH
Average price after the filter: 36.5 UAH
Rows: 7 → 3
```

A single value of `9999` made the average 46 times too big. Three filters brought it back to a believable 36.5 hryvnias. But look at the last line: **only three of the seven records are left**. Only Kyiv, Lviv and Odesa kept a price. We will talk about this in the section on risks.

```text
Filtering = a barrier between chaos and meaning
```

??? question "Check yourself"
    Why is `.query("price > 0")` not enough, so that we also need an upper limit?

    ??? success "Answer"
        Zero catches only one kind of error. A placeholder value like `9999` is positive too, but physically impossible. You choose the limit (here 500 hryvnias) from your knowledge of the subject: a loaf of bread does not cost as much as a TV.

---

#### 🔬 Filtering in different fields

Filtering was not invented by pandas. You use it every day without noticing: the spam filter in your email, noise-cancelling headphones, "unread only" in a messenger.

**🧾 Texts (NLP).** Words like "in", "on", "and" appear in every sentence, so they tell you nothing about the content. These are **stop words**, that is, noise. Keywords are the signal.

```mermaid
flowchart LR
    Text --> StopWordsRemoval --> MeaningfulWords
```

**🔊 Signals and audio.** A *low-pass filter* removes high-frequency hiss. *Smoothing* reduces the small jitter of a curve.

**🖼️ Images.** A *median filter* removes "grain" (single broken pixels). A *Gaussian* filter softly blurs and smooths.

**📊 Logs and systems.** Out of a hundred thousand log lines, an engineer cares only about `error`, `warning` or one particular event.

```mermaid
flowchart LR
    Logs --> FilterErrors --> UsefulData
```

The same pattern works without pandas too, on ordinary Python lists:

```python
logs = [
    "INFO  parcel #101 sent to Lviv",
    "INFO  parcel #102 sent to Odesa",
    "ERROR parcel #103: no address",
    "INFO  parcel #104 sent to Dnipro",
    "WARN  parcel #105: delay at the warehouse",
]
problems = [line for line in logs if line.startswith(("ERROR", "WARN"))]
print(f"Total records: {len(logs)}, with problems: {len(problems)}")
for line in problems:
    print(line)

stop_words = {"in", "on", "by", "and", "the", "too"}
text = "bread in Kharkiv rose by 10 and buckwheat too"
words = [w for w in text.split() if w not in stop_words]
print(words)
```

```text
Total records: 5, with problems: 2
ERROR parcel #103: no address
WARN  parcel #105: delay at the warehouse
['bread', 'Kharkiv', 'rose', '10', 'buckwheat']
```

```text
Filtering is a universal pattern in all systems
```

---

#### 🎯 Targeted and granular analysis

!!! note "📖 Story"
    Anna shows Marta the average price of the "food basket": 53.5 hryvnias. Marta asks: "53.5 hryvnias for *what*?" Anna realises that she has mixed a loaf of bread and a litre of oil into one number. Such a number means nothing.

A filter **changes the context of the analysis**. It lets you isolate a phenomenon and look at it separately. This is what people do in marketing ("only women aged 25–34", "only high-value customers"), and this is what Anna will do:

```mermaid
flowchart TD
    Data --> Filter
    Filter --> Subset
    Subset --> Analysis
```

```python
import pandas as pd

prices = pd.DataFrame({
    "market":    ["Kyiv", "Kyiv", "Kharkiv", "Kharkiv", "Lviv", "Lviv", "Dnipro", "Dnipro"],
    "commodity": ["Rye bread", "Oil"] * 4,
    "price":     [36.0, 70.0, 33.0, 79.0, 35.0, 66.0, 34.0, 75.0],
})
print(f"Average price of “everything”: {prices['price'].mean():.1f} UAH  ← bread and oil mixed")

bread = prices.query("commodity == 'Rye bread'")
print(f"Average bread price: {bread['price'].mean():.1f} UAH")

east = prices["market"].isin(["Kharkiv", "Dnipro"])
oil = prices["commodity"] == "Oil"
print(f"Oil in the east: {prices[east & oil]['price'].mean():.1f} UAH")
print(f"Oil elsewhere:   {prices[~east & oil]['price'].mean():.1f} UAH")
```

```text
Average price of “everything”: 53.5 UAH  ← bread and oil mixed
Average bread price: 34.5 UAH
Oil in the east: 77.0 UAH
Oil elsewhere:   68.0 UAH
```

The overall average hid a pattern that you can see only after two filters: **in the east oil is 9 hryvnias more expensive**. The `~` sign flips the mask ("not the east").

Now Anna can give Marta not a table but a **headline with a conclusion**: "Oil in the east is 13% more expensive, so it is worth putting it into the parcels for Kharkiv and Dnipro".

```text
Without filtering all patterns get mixed up
```

??? question "Check yourself"
    Why can't you compare the "average price of everything" between two cities, if one city has more oil records and the other has more bread records?

    ??? success "Answer"
        The difference will show the mix of records, not the prices. The city with a larger share of oil will "get more expensive" even if no price has changed. First filter down to one product, then compare.

---

#### 🧪 Filtering as the basis of experiments

!!! note "📖 Story"
    The fund wants to find out whether SMS reminders help. Do families come to collect a parcel more often if you remind them? Anna splits the list of families into two groups: those who got an SMS and those who did not.

Filtering is the basis of **A/B tests**, **clinical trials** and **causal inference** (the search for cause-and-effect links). The idea is to create controlled groups that differ in only one factor.

```mermaid
flowchart LR
    Population --> Filter --> GroupA
    Population --> Filter --> GroupB
```

```python
import pandas as pd

families = pd.DataFrame({
    "family_id": [1, 2, 3, 4, 5, 6, 7, 8],
    "sms":       [True, False, True, False, True, False, True, False],
    "came":      [True, False, True, True, True, False, False, False],
})
group_a = families[families["sms"]]       # got the SMS reminder
group_b = families[~families["sms"]]      # did not get it
print(f"Came with SMS:     {group_a['came'].mean():.0%}")
print(f"Came without SMS:  {group_b['came'].mean():.0%}")
```

```text
Came with SMS:     75%
Came without SMS:  25%
```

The mean of `True`/`False` equals the share of `True`, so one operation gives you a percentage. The difference is large, but the conclusion is correct only if the groups were formed **at random**. If only those who left a phone number got the SMS, then maybe these are simply more responsible families.

```text
Without filtering there is no valid experiment
```

---

#### 🔗 Group-level Filtering (an advanced pattern)

So far we have filtered **rows**. But sometimes you need to drop a whole **group**: a market, a region or a customer. For example, to keep only groups with revenue > 10,000 or regions with a population above X.

!!! note "📖 Story"
    In the ranking "the most expensive bread" Anna sees Chernivtsi in first place: 52 hryvnias. But only **one** record from one volunteer came from there. Marta will not redistribute the budget because of one number.

```mermaid
flowchart TD
    Data --> GroupBy
    GroupBy --> Aggregate
    Aggregate --> FilterGroups
```

```python
import pandas as pd

prices = pd.DataFrame({
    "market": ["Kyiv"] * 4 + ["Lviv"] * 3 + ["Chernivtsi"] * 1,
    "price":  [36.0, 37.0, 38.0, 39.0, 35.0, 35.5, 36.0, 52.0],
})
print(prices.groupby("market")["price"].agg(["count", "mean"]))

reliable = prices.groupby("market").filter(lambda g: len(g) >= 3)
print()
print("Markets with enough observations:", reliable["market"].unique().tolist())
```

```text
            count  mean
market                 
Chernivtsi      1  52.0
Kyiv            4  37.5
Lviv            3  35.5

Markets with enough observations: ['Kyiv', 'Lviv']
```

`groupby(...).filter(...)` receives each group as a whole and decides: "keep the whole group or remove it all". The condition can be any aggregate: a count, a sum, a mean.

```text
Filtering works at the level of structure
```

??? question "Check yourself"
    How do you keep only the markets where the **average** price is higher than 36 hryvnias?

    ??? success "Answer"
        `prices.groupby("market").filter(lambda g: g["price"].mean() > 36)`.

---

#### ⚡ Filtering as system optimisation

With big data, filtering is a matter of survival. If you remove what you do not need right at the entrance, the system uses less RAM and CPU, models train faster, and the answer arrives with less delay (latency).

```mermaid
flowchart LR
    RawData --> EarlyFilter --> SmallData --> Processing
```

**On real data.** The WFP price file `data/wfp_food_prices_ukr.csv` has 112 thousand rows and 16 columns. Anna needs only rye bread and four columns:

```python
import pandas as pd

full = pd.read_csv("data/wfp_food_prices_ukr.csv", parse_dates=["date"])
print(f"All:    {len(full):>7,} rows, {full.memory_usage(deep=True).sum() / 1e6:5.1f} MB")

cols = ["date", "market", "commodity", "price"]
small = pd.read_csv("data/wfp_food_prices_ukr.csv", usecols=cols, parse_dates=["date"])
small = small[small["commodity"] == "Bread (rye)"]
print(f"Needed: {len(small):>7,} rows, {small.memory_usage(deep=True).sum() / 1e6:5.1f} MB")
```

```text
All:    112,259 rows,  22.7 MB
Needed:   1,934 rows,   0.1 MB
```

Filtering by columns (`usecols`) and by rows made the data 200 times smaller before the analysis even started.

```text
Filter early → compute fast
```

---

#### ⚠️ CRITICAL RISKS

A filter that removes noise removes truth just as easily. Here are three traps.

##### ❌ Removing valid data

A bank that "cleans" its data of suspiciously large transactions may accidentally remove exactly the **fraud**, the very thing it needed to find. An anomaly is not always an error; sometimes it is the main signal.

##### ❌ Bias

!!! note "📖 Story"
    Anna decides: "I will take only the markets with a full history for the quarter, it is cleaner that way". The report comes out calm: bread went up by 3%. And Kharkiv, where the series broke off in February, did not get into the report.

```mermaid
flowchart TD
    Data --> Filter --> BiasedData --> WrongModel
```

```python
import pandas as pd

prices = pd.DataFrame({
    "market": ["Kyiv"] * 3 + ["Lviv"] * 3 + ["Kharkiv"] * 2,
    "month":  ["2024-01", "2024-02", "2024-03"] * 2 + ["2024-01", "2024-02"],
    "price":  [36.0, 36.5, 37.0, 35.0, 35.5, 36.0, 34.0, 45.0],
})
# "I will take only markets with a full history, it is cleaner"
counts = prices.groupby("market")["month"].transform("count")
complete = prices[counts == 3]
print("Markets left:", complete["market"].unique().tolist())

jump = prices.groupby("market")["price"].agg(lambda s: s.iloc[-1] / s.iloc[0] - 1)
print(jump.map("{:+.0%}".format))
```

```text
Markets left: ['Kyiv', 'Lviv']
market
Kharkiv    +32%
Kyiv        +3%
Lviv        +3%
Name: price, dtype: str
```

Data does not break off at random. Most often it disappears exactly where something bad is happening: shelling, occupation, a market closing. In the real WFP dataset, this is how the series of occupied and frontline regions break off. A filter "only complete series" systematically removes the most important places.

A classic example works the same way: if you analyse **only active users**, you will never see those who left (churn).

##### ❌ Over-filtering

Each new condition narrows the sample. After five conditions, your conclusion may rest on a single row, and one row makes no statistics.

```python
import pandas as pd

prices = pd.DataFrame({
    "market":    ["Kyiv", "Kyiv", "Lviv", "Kharkiv", "Kharkiv", "Odesa"],
    "commodity": ["Rye bread"] * 6,
    "month":     ["2024-05", "2024-06", "2024-06", "2024-05", "2024-06", "2024-06"],
    "price":     [37.0, 38.0, 36.0, 40.0, 41.0, 35.0],
})
narrow = prices.query("market == 'Kharkiv' and month == '2024-06' and price > 40.5")
print(narrow)
print(f"A conclusion about “Kharkiv bread” based on {len(narrow)} row(s)?")
```

```text
    market  commodity    month  price
4  Kharkiv  Rye bread  2024-06   41.0
A conclusion about “Kharkiv bread” based on 1 row(s)?
```

```text
Filtering can destroy reality
```

??? question "Check yourself"
    Anna filtered "only the families that received a parcel at least three times" and found that 95% are satisfied with the fund. What is wrong?

    ??? success "Answer"
        This is selection bias. Unhappy families probably stopped coming and did not pass the "three times" filter. The sample consisted of loyal families from the start.

---

#### 🧠 Filtering as control over reality

```mermaid
flowchart TD
    Reality --> Data --> Filter --> Interpretation
```

What you have filtered is what you analyse. Everything else does not exist for your conclusion. That is why an experienced analyst asks three questions after every filter:

```text
What did I remove?
What did I keep?
What did I lose?
```

Anna makes these questions part of the code. She runs the filters step by step and after each one prints how many rows are left and **which markets** disappeared:

```python
import pandas as pd

raw = pd.DataFrame({
    "market":    ["Kyiv", "Lviv", "Dnipro", "Odesa", "Odesa", "Chernivtsi", "Kharkiv", "Kyiv"],
    "commodity": ["Rye bread"] * 7 + ["Buckwheat"],
    "price":     [38.0, 36.5, 0.0, 35.0, 35.0, 9999.0, None, 64.0],
})

steps = [
    ("bread only",       lambda d: d[d["commodity"] == "Rye bread"]),
    ("no duplicates",  lambda d: d.drop_duplicates()),
    ("no gaps",   lambda d: d.dropna(subset=["price"])),
    ("0 < price < 500",  lambda d: d.query("0 < price < 500")),
]
df = raw
for name, step in steps:
    after = step(df)
    removed = sorted(set(df["market"]) - set(after["market"]))
    print(f"{name:16} {len(df)} → {len(after)}  markets gone: {removed}")
    df = after
```

```text
bread only       8 → 7  markets gone: []
no duplicates    7 → 6  markets gone: []
no gaps          6 → 5  markets gone: ['Kharkiv']
0 < price < 500  5 → 3  markets gone: ['Chernivtsi', 'Dnipro']
```

Now the report for Marta will have an honest note: "There are no prices for Kharkiv, Dnipro and Chernivtsi, or they are incorrect. The conclusion applies to three cities". This is not a weakness of the report but its reliability.

---

#### 🔥 Summary

```mermaid
flowchart LR
    Data --> Filter --> Subset --> Insight
```

- Aggregation is **compression**, filtering is **focus**.
- A filter is built from a `True`/`False` mask. You combine conditions with `&`, `|`, `~` and `isin`, and `query` gives a readable form.
- A filter removes physical and semantic noise, isolates segments, forms groups for experiments and speeds up computation (*filter early*).
- `groupby().filter()` removes whole groups, for example markets with few observations.
- Every filter is a decision about what counts as reality. Print what disappeared: otherwise selection bias or over-filtering will quietly change your conclusion.

```text
Filtering is not about data
Filtering is about controlling attention
```

---

### 📈 3.3 Grouping

!!! note "📖 Story"
    Monday morning. Marta Petrivna comes to Anna with a cup of coffee:
    "Anna, tell me in one number: how much does food cost now?"
    Anna opens the price table, calculates the mean of the whole `price` column and gets… 52.875 hryvnias.
    "And what is that for?" Marta is surprised. "For bread? For buckwheat? Per kilogram or per loaf?"
    Anna understands: one average over the whole table has mixed bread with buckwheat. The number is correct, but it says nothing.

**An everyday example.** Imagine a teacher says: "The school's average grade is 8.1". That explains nothing. But if the teacher breaks the grades down **by class** ("5-A: 9.2, 5-B: 6.4"), you can see where the problem is. We did not add new data, we only **split** it into groups.

```python
import pandas as pd

prices = pd.DataFrame({
    "market":    ["Kyiv", "Kyiv", "Lviv", "Lviv", "Kharkiv", "Kharkiv", "Odesa", "Odesa"],
    "commodity": ["Rye bread", "Buckwheat"] * 4,
    "price":     [42, 68, 38, 61, 35, 74, 40, 65],
})

print("Average price over the whole table:", prices["price"].mean())
```

```text
Average price over the whole table: 52.875
```

Now a small change: we add `groupby("commodity")`, which means "first sort by product".

```python
by_commodity = prices.groupby("commodity")["price"].mean()
print(by_commodity)
```

```text
commodity
Buckwheat    67.00
Rye bread    38.75
Name: price, dtype: float64
```

Now instead of "52.875 of who knows what" there are two meaningful numbers: a loaf of rye bread costs 38.75 hryvnias on average, a kilogram of buckwheat costs 67 hryvnias. The number 52.875 was not an arithmetic error. The error was in the question: we compared things that must not be mixed (remember the rule from aggregation: **do not mix different units of measurement**).

```text
Grouping = making the data show its structure
```

People group things naturally: we sort laundry by colour, books by shelf, expenses by category. This is how we understand the world. In analytics grouping does the same: it **splits a system into parts** so that you can see how these parts differ.

??? question "Check yourself"
    Why is the average of 52.875 hryvnias over the whole table useless to Marta?

    ??? success "Answer"
        It mixes prices of different products in different units (a loaf and a kilogram). Grouping by `commodity` separates these "worlds" and gives one meaningful number for each.

---

#### 🔍 1. Split-Apply-Combine (the core of it all)

```mermaid
flowchart LR
    Data --> Split --> Apply --> Combine
```

**Split → apply → combine.** SQL (`GROUP BY`), pandas, Spark and all Big Data systems use this scheme. If you understand it once, you will understand grouping everywhere.

**An everyday example.** After a collection, volunteers sort a box of donations:

1. **Split.** They sort everything into piles: cereals, canned food, hygiene products.
2. **Apply.** They calculate something in each pile: the number of items, the weight, the expiry date.
3. **Combine.** They write it into a short report, one line per pile.

Anna wanted to see what pandas does "under the hood". Here is each step separately:

```python
groups = prices.groupby("commodity")
print("What kind of object:", type(groups).__name__)
print("Number of groups:", groups.ngroups)

# Split: let's see what pieces pandas cut the table into
for name, part in groups:
    print(f"\n--- group “{name}” ({len(part)} rows) ---")
    print(part)

# Apply + Combine
print("\nApply + Combine:")
print(groups["price"].mean())
```

```text
What kind of object: DataFrameGroupBy
Number of groups: 2

--- group “Buckwheat” (4 rows) ---
    market  commodity  price
1     Kyiv  Buckwheat     68
3     Lviv  Buckwheat     61
5  Kharkiv  Buckwheat     74
7    Odesa  Buckwheat     65

--- group “Rye bread” (4 rows) ---
    market  commodity  price
0     Kyiv  Rye bread     42
2     Lviv  Rye bread     38
4  Kharkiv  Rye bread     35
6    Odesa  Rye bread     40

Apply + Combine:
commodity
Buckwheat    67.00
Rye bread    38.75
Name: price, dtype: float64
```

Look at the first line of the output: `groupby` returns not a table but a `DataFrameGroupBy` object. It is **lazy**: until you ask for an aggregation (`mean`, `sum`, `agg`…), it only remembers how to split the data. The calculation happens only at the Apply step.

```mermaid
flowchart TD
    Data --> Split
    Split --> Groups
    Groups --> Apply
    Apply --> Results
    Results --> Combine
    Combine --> Output
```

| Step | What happens | In pandas |
|---|---|---|
| **Split** | rows are divided by a key: category, region, class | `groupby("commodity")` |
| **Apply** | we apply a function to each group: `mean`, `sum`, `count` or our own logic | `["price"].mean()`, `.agg(...)` |
| **Combine** | the results are collected into a new compact structure that is easy to read | the result: a `Series` or a `DataFrame` |

??? question "Check yourself"
    Anna wrote `g = prices.groupby("market")` and saw nothing. Why?

    ??? success "Answer"
        `groupby` is lazy: it only creates a "splitting plan". To get a result you need an aggregation, for example `g["price"].mean()`.

---

##### Apply comes in different kinds: `agg` and `transform`

!!! note "📖 Story"
    One average is not enough for Marta: "And what is the spread? Where is it cheapest, where is it most expensive?"
    Taras asks something quite different: "For each city I need to know how much more expensive it is than the average for its product".
    The scheme is the same, Split-Apply-Combine, but Apply is different.

**`agg`: several summaries per group:**

```python
summary = prices.groupby("commodity")["price"].agg(["mean", "min", "max", "count"])
print(summary)
```

```text
            mean  min  max  count
commodity                        
Buckwheat  67.00   61   74      4
Rye bread  38.75   35   42      4
```

You can give the columns clear names and add your own function (*custom logic*):

```python
summary = prices.groupby("commodity").agg(
    avg_price=("price", "mean"),
    cheapest=("price", "min"),
    priciest=("price", "max"),
    spread=("price", lambda s: s.max() - s.min()),
)
print(summary)
```

```text
           avg_price  cheapest  priciest  spread
commodity                                       
Buckwheat      67.00        61        74      13
Rye bread      38.75        35        42       7
```

**`transform`: the group summary, "spread" back onto every row:**

```python
# transform returns a value FOR EVERY ROW, not one per group
prices["avg_for_commodity"] = prices.groupby("commodity")["price"].transform("mean")
prices["diff_pct"] = ((prices["price"] / prices["avg_for_commodity"] - 1) * 100).round(1)
print(prices)
```

```text
    market  commodity  price  avg_for_commodity  diff_pct
0     Kyiv  Rye bread     42              38.75       8.4
1     Kyiv  Buckwheat     68              67.00       1.5
2     Lviv  Rye bread     38              38.75      -1.9
3     Lviv  Buckwheat     61              67.00      -9.0
4  Kharkiv  Rye bread     35              38.75      -9.7
5  Kharkiv  Buckwheat     74              67.00      10.4
6    Odesa  Rye bread     40              38.75       3.2
7    Odesa  Buckwheat     65              67.00      -3.0
```

Now Taras sees something interesting: Kharkiv has the **cheapest** bread (−9.7%) but the **most expensive** buckwheat (+10.4%). Without comparing "inside the group" you cannot see this, because buckwheat is always more expensive than bread.

The difference between them is in the **shape of the result**:

```python
print("agg       →", prices.groupby("commodity")["price"].agg("mean").shape)
print("transform →", prices.groupby("commodity")["price"].transform("mean").shape)
print("table     →", prices.shape)
```

```text
agg       → (2,)
transform → (8,)
table     → (8, 5)
```

```text
agg       = one row per group      (a report for Marta)
transform = one value per row      (a new column for further analysis)
```

??? question "Check yourself"
    You need to add to each row a column "the city's share of the total number of parcels in its region". What will you use: `agg` or `transform`?

    ??? success "Answer"
        `transform("sum")`: you need the region's total **in every row**, to divide the city's number of parcels by it. `agg` would give only one row per region.

---

#### 📊 2. Grouping as a search for structure

```mermaid
flowchart LR
    RawData --> Grouping --> Structure --> Insight
```

Without grouping the data looks like noise: there are no segments and no difference between the parts of the system. Anna saw this in the first scene: "52.875" gives no structure. Splitting by product gave it at once.

**A simple business example:**

```text
Total sales = 1 million             ❌ nothing is clear

West   → 500k
Centre → 300k                       ✅ a structure has appeared:
East   → 200k                          one region gives half
```

```text
Grouping = the difference between "data" and "understanding"
```

!!! tip "Big Idea for Marta"
    Not "Here are the average prices by product", but **"Buckwheat in Kharkiv is 10% more expensive than average: in the parcels for Kharkiv it is worth replacing it with a grain that is cheaper locally"**. Grouping gave the fact, and the headline with a conclusion turned it into a decision.

---

#### 🎯 3. Segmentation (Business View)

!!! note "📖 Story"
    The fund is preparing a mailing for the birthday of "Bread Basket". Marta asks: "Should we send all donors the same letter?" Anna answers: "No. Let's split them into groups by how often they help. Different groups behave differently".

```mermaid
flowchart TD
    Population --> Grouping --> Segments --> Strategy
```

Segmentation is grouping with a business goal: **different groups need different actions**.

**Types of segmentation:**

- **Demographic**: age, gender, income, city.
- **Behavioural**: purchases (donations in our case), activity, *retention* (whether a person comes back).

**An everyday example.** You look for teenagers on TikTok and for adult professionals on LinkedIn. One advert "for everyone" will not work anywhere.

In pandas we often first **create** the grouping key (`pd.cut` cuts numbers into intervals) and then group:

```python
donors = pd.DataFrame({
    "donor":     ["Olena", "Ihor", "Sofiia", "Maksym", "Iryna", "Bohdan", "Nadiia", "Artem"],
    "donations": [1, 12, 3, 24, 2, 9, 15, 1],      # how many times they donated in a year
    "total_uah": [200, 6000, 900, 30000, 300, 2700, 9000, 5000],
})

donors["segment"] = pd.cut(
    donors["donations"],
    bins=[0, 2, 10, 100],
    labels=["one-off", "regular", "constant"],
)
print(donors)
print()
print(donors.groupby("segment", observed=True)["total_uah"].agg(["count", "sum", "mean"]))
```

```text
    donor  donations  total_uah   segment
0   Olena          1        200   one-off
1    Ihor         12       6000  constant
2  Sofiia          3        900   regular
3  Maksym         24      30000  constant
4   Iryna          2        300   one-off
5  Bohdan          9       2700   regular
6  Nadiia         15       9000  constant
7   Artem          1       5000   one-off

          count    sum          mean
segment                             
one-off       3   5500   1833.333333
regular       2   3600   1800.000000
constant      3  45000  15000.000000
```

`donations` is how many times a person donated during the year, and `total_uah` is the total amount in hryvnias.

Three constant donors gave 45,000 hryvnias out of 54,100, which is more than 80%. They deserve a personal letter with thanks and a report. A short reminder is enough for one-off donors.

!!! warning "A trap in this very output"
    The mean of the one-off donors (1833 hryvnias) is almost equal to the mean of the regular ones (1800 hryvnias). The reason is **Artem**: one donation of 5000 hryvnias. Without that donor, the mean of one-off donors is ≈ 250 hryvnias. Remember from aggregation: the mean is sensitive to outliers. Before you draw a conclusion about a segment, look at `count` and at the median.

`observed=True` means "show only the categories that really occur in the data". The `segment` key is categorical (`category`), and without this parameter pandas would show empty categories too.

```text
Without segmentation a business is blind: different groups ≠ one behaviour
```

??? question "Check yourself"
    Why didn't Anna compare the segments by `mean` only?

    ??? success "Answer"
        One outlier (Artem, 5000 hryvnias) "pulled up" the mean of one-off donors. For a conclusion you also need `count` (how many people are in the group) and a robust statistic: the median.

---

#### 🤖 4. Clustering (the ML level)

!!! note "📖 Story"
    Marta wants to divide the cities into "expensive" and "cheap" ones, to put together the parcels differently. "And where is the border?" Anna asks. "40 hryvnias for bread? 38?" There is no ready category. Then an **algorithm** can find the groups.

**If there are no groups, an algorithm creates them.** Clustering is automatic grouping: objects with similar features end up in the same group.

**An everyday example.** At a school disco nobody hands out signs "group 1", "group 2", but after 10 minutes the students gather into companies by interests. An algorithm does the same with data points: it looks for who is "closer" to whom.

```mermaid
flowchart LR
    Data --> Distance
    Distance --> Clustering
    Clustering --> Clusters
```

This example needs the scikit-learn library (the other examples do not): `pip install scikit-learn`.

```python
from sklearn.cluster import KMeans

markets = pd.DataFrame({
    "market":   ["Kyiv", "Lviv", "Kharkiv", "Odesa", "Dnipro", "Chernivtsi"],
    "bread":    [44, 41, 33, 42, 34, 31],
    "buckwheat": [72, 70, 58, 71, 60, 56],
})

model = KMeans(n_clusters=2, n_init=10, random_state=0)
markets["cluster"] = model.fit_predict(markets[["bread", "buckwheat"]])
print(markets.sort_values("cluster"))
print()
print(markets.groupby("cluster")[["bread", "buckwheat"]].mean().round(1))
```

```text
       market  bread  buckwheat  cluster
0        Kyiv     44         72        0
1        Lviv     41         70        0
3       Odesa     42         71        0
2     Kharkiv     33         58        1
4      Dnipro     34         60        1
5  Chernivtsi     31         56        1
```

```text
         bread  buckwheat
cluster                  
0         42.3       71.0
1         32.7       58.0
```

The algorithm found two groups of cities on its own. Then an ordinary `groupby` on the new `cluster` column describes each group. The cluster numbers (0, 1) mean nothing by themselves. It is the analyst who names the groups ("more expensive markets", "cheaper markets").

**Popular algorithms:** k-means (you set the number of groups), hierarchical clustering (builds a similarity "tree"), DBSCAN (looks for dense clusters and marks lonely points as noise).

**The essence of any clustering:** the greatest similarity **inside** a group and the greatest difference **between** groups.

```text
Clustering = automatic grouping
```

??? question "Check yourself"
    How is clustering different from `pd.cut` in the previous example?

    ??? success "Answer"
        With `pd.cut` a person sets the group borders (`bins=[0, 2, 10, 100]`). In clustering the algorithm finds the borders from how similar the objects are. A person still has to interpret the groups.

---

#### 🏗️ 5. Hierarchical grouping (Multi-level)

!!! note "📖 Story"
    The quarterly report. Marta asks: "How many parcels did we give out?" Anna answers: "1320". "And where the most?" "In the East". "And in which city?" "In Kharkiv, all 590 parcels of the East". In one minute the conversation went through three levels of detail.

Grouping becomes really powerful when the data has **several levels**:

```mermaid
flowchart TD
    Country --> Region --> City --> Store
```

Other examples of hierarchies: company → department → team; river → basin → sub-basin.

Two ways of moving through a hierarchy:

- **roll-up** (generalising): from cities we go up to regions, from regions to the country;
- **drill-down** (detailing): from "East: 590" we go down to "Kharkiv: 590".

```mermaid
flowchart LR
    Detail --> Aggregate --> Summary
    Summary --> DrillDown --> Detail
```

In pandas the levels are simply **several keys** in `groupby`:

```python
kits = pd.DataFrame({
    "region": ["West", "West", "West", "Centre", "Centre", "East", "East", "South"],
    "market": ["Lviv", "Lviv", "Chernivtsi", "Kyiv", "Dnipro", "Kharkiv", "Kharkiv", "Odesa"],
    "month":  ["2024-01", "2024-02", "2024-01", "2024-01", "2024-02", "2024-01", "2024-02", "2024-02"],
    "kits":   [120, 90, 40, 200, 150, 310, 280, 130],
})

print("Roll-up: all of Ukraine →", kits["kits"].sum(), "parcels\n")
print("Level 1: regions")
print(kits.groupby("region")["kits"].sum().sort_values(ascending=False))
print("\nLevel 2: region → market (drill-down):")
print(kits.groupby(["region", "market"])["kits"].sum())
```

```text
Roll-up: all of Ukraine → 1320 parcels

Level 1: regions
region
East      590
Centre    350
West      250
South     130
Name: kits, dtype: int64

Level 2: region → market (drill-down):
region  market    
Centre  Dnipro        150
        Kyiv          200
East    Kharkiv       590
South   Odesa         130
West    Chernivtsi     40
        Lviv          210
Name: kits, dtype: int64
```

Two keys give a **MultiIndex**: an index with two levels. If the keys are "what" × "when", it is handy to turn the second level into columns with `unstack`:

```python
table = kits.groupby(["region", "month"])["kits"].sum().unstack(fill_value=0)
print(table)
```

```text
month   2024-01  2024-02
region                  
Centre      200      150
East        310      280
South         0      130
West        160       90
```

Now you can see that the South started to receive parcels only in February, and that the West received almost half as many a month later. Both facts are a reason to ask questions ("why?"), that is, for diagnostic analytics.

```text
Hierarchy = control over the scale of analysis
```

??? question "Check yourself"
    Marta sees "West: 250" and asks: "But where exactly?". What operation does Anna perform and what does it look like in code?

    ??? success "Answer"
        A drill-down: she adds the next level of the hierarchy to the key, `kits.groupby(["region", "market"])["kits"].sum()`, and looks at the `West` rows (Lviv: 210, Chernivtsi: 40).

---

#### ⚙️ 6. Grouping in a Data Pipeline

Grouping rarely lives on its own. Usually it is **one link of a pipeline**:

```mermaid
flowchart LR
    RawData --> Filter --> Group --> Aggregate --> Model
```

!!! note "📖 Story"
    Marta: "In which city did bread get more expensive the most from January to June?" Anna builds the answer in one chain. Each line of code is one step of the pipeline.

```python
prices = pd.DataFrame({
    "market":    ["Kyiv", "Kyiv", "Lviv", "Lviv", "Kharkiv", "Kharkiv", "Odesa", "Odesa"],
    "commodity": ["Rye bread"] * 8,
    "month":     ["2024-01", "2024-06"] * 4,
    "price":     [40, 45, 37, 39, 33, 41, 39, 42],
})

growth = (
    prices
    .query("commodity == 'Rye bread'")                          # Filter
    .groupby(["market", "month"])["price"].mean()                  # Group + Aggregate
    .unstack("month")                                              # months → columns
    .assign(growth_pct=lambda t: ((t["2024-06"] / t["2024-01"] - 1) * 100).round(1))
    .sort_values("growth_pct", ascending=False)
)
print(growth)
```

```text
month    2024-01  2024-06  growth_pct
market                               
Kharkiv     33.0     41.0        24.2
Kyiv        40.0     45.0        12.5
Odesa       39.0     42.0         7.7
Lviv        37.0     39.0         5.4
```

The headline for Marta: **"Bread in Kharkiv got 24% more expensive in half a year, twice as fast as in Kyiv"**. This is not "Bread prices by city". On a chart Anna would make Kharkiv a bright colour and the other cities grey (the SWD principle: one accent, the rest is context).

**Where else grouping is a key operation:**

- **feature engineering**: columns like "the average price of a product in the region" or "the deviation from the average" (`transform` from section 1);
- **ML preprocessing**: aggregating raw events to the level "one row per customer/city";
- **dashboards**: each KPI tile is a `groupby` + an aggregation;
- **OLAP**: data cubes with roll-up/drill-down (section 5).

```text
Without grouping there is no feature engineering
```

---

#### ⚠️ 7. Typical mistakes

##### ❌ 1. The wrong key

!!! note "📖 Story"
    Taras brought a table typed by hand by three volunteers. Anna groups by city and sees Kyiv… three times.

```python
raw = pd.DataFrame({
    "market": ["Kyiv", "Kyiv ", "kyiv", "Lviv", "Lviv"],
    "price":  [42, 44, 40, 38, 39],
})
print("Before cleaning:")
print(raw.groupby("market")["price"].mean())

raw["market"] = raw["market"].str.strip().str.capitalize()
print("\nAfter cleaning:")
print(raw.groupby("market")["price"].mean())
```

```text
Before cleaning:
market
Kyiv     42.0
Kyiv     44.0
Lviv     38.5
kyiv     40.0
Name: price, dtype: float64

After cleaning:
market
Kyiv    42.0
Lviv    38.5
Name: price, dtype: float64
```

For pandas, `"Kyiv"`, `"Kyiv "` (with a space) and `"kyiv"` are **three different keys**. One city fell apart into three groups, and the structure broke. A wrong or "dirty" category destroys grouping silently, without any error. So before `groupby`, check the unique values of the key: `raw["market"].unique()`.

##### ❌ 2. Grouping that is too coarse → details are lost
##### ❌ 3. Grouping that is too detailed → the noise comes back

**An everyday example.** If you look at your weight **every day**, it jumps by a kilogram because of water and dinner (noise). If you look once a **year**, you will miss that you gained three kilograms in spring (lost detail). The trend is best seen **monthly**.

```python
import numpy as np

rng = np.random.default_rng(7)
days = pd.date_range("2024-01-01", "2024-06-30", freq="D")
bread = pd.DataFrame({
    "date": days,
    # slow price growth + daily random "noise"
    "price": (36 + np.arange(len(days)) * 0.03 + rng.normal(0, 1.5, len(days))).round(1),
})

by_day = bread.groupby("date")["price"].mean()
by_month = bread.groupby(bread["date"].dt.to_period("M"))["price"].mean().round(2)
by_year = bread.groupby(bread["date"].dt.year)["price"].mean().round(2)

print("By day:    ", len(by_day), "values, first five:", by_day.head().tolist())
print("By year:   ", by_year.to_dict())
print("By month:")
print(by_month)
```

```text
By day:     182 values, first five: [36.0, 36.5, 35.6, 34.8, 35.4]
By year:    {2024: 38.45}
By month:
date
2024-01    35.78
2024-02    37.42
2024-03    38.16
2024-04    39.02
2024-05    39.74
2024-06    40.59
Freq: M, Name: price, dtype: float64
```

- **By day** (too detailed): the price goes up and down (36.0 → 36.5 → 35.6 → 34.8). The trend drowns in the noise.
- **By year** (too coarse): one number, 38.45, and the growth has vanished completely.
- **By month**: you can clearly see steady growth of about 1 hryvnia every month. This is exactly what Anna will show Marta.

```text
Granularity (level of detail) = the key to correct grouping
```

For more about grouping by time (`resample`), see the "Time Analysis" pattern.

??? question "Check yourself"
    Anna grouped the prices **by every single market and every day** and got thousands of groups with one record in each. Which typical mistake is this?

    ??? success "Answer"
        Grouping that is too detailed: with one value per group, aggregation "compresses" nothing, and the noise comes back. Go up a level: market × month or region × week.

---

#### 🌍 On real data

The same thing on the WFP data from this book: the average price of rye bread in 2025 by market.

```python
df = pd.read_csv("data/wfp_food_prices_ukr.csv", parse_dates=["date"])
bread_2025 = df[(df["commodity"] == "Bread (rye)")
                & (df["date"].dt.year == 2025)
                & (df["market"] != "National Average")]

by_market = (bread_2025.groupby("market")["price"]
             .agg(["mean", "count"])
             .round(2)
             .sort_values("mean", ascending=False))
print("Markets:", len(by_market))
print(by_market.head(3))
print("...")
print(by_market.tail(3))
```

```text
Markets: 23
               mean  count
market                    
Zaporizhzhya  81.82      3
Chernivtsi    62.77      3
Odesa         57.60      3
...
           mean  count
market                
Ternopyl  40.57      3
Zhytomyr  39.25      3
Cherkasy  36.93      3
```

The difference between the most expensive and the cheapest market is more than double. But look at `count`: for 2025 there are only **3 records** per market. The conclusion "bread is the most expensive in Zaporizhzhia" is a hypothesis to check (what kind of bread, which dates, is there an outlier), not a ready fact for Marta. That is why you should always show `count` next to `mean`.

---

#### 🔥 Summary

| If… | then… |
|---|---|
| **filtering** | focus: we throw away what we do not need |
| **aggregation** | compression: thousands of rows → one number |
| **grouping** | splitting reality into parts to see how they differ |

```mermaid
flowchart LR
    Data --> Grouping --> Structure --> Insight
```

How your thinking changes with experience:

- a **junior** thinks: "I'm doing a `groupby`";
- a **mid-level** analyst: "I'm segmenting customers/markets";
- a **senior**: "I'm moving through the hierarchy: roll-up and drill-down";
- an **architect**: "I'm splitting the system into subsystems and looking for the one that behaves differently".

```text
Grouping is a way to see a system through its parts
```

!!! tip "Anna's 3-minute story"
    "One average over the whole table told us nothing. When I split the prices by product and city, a structure appeared: bread in Kharkiv is getting more expensive twice as fast as in Kyiv, and buckwheat there is 10% more expensive than average. I suggest changing the contents of the parcel for Kharkiv and watching prices monthly, not daily and not once a year".

### 🔄 3.4. Comparison

A single number means nothing until there is something to compare it with.

!!! note "📖 Story"
    Monday morning. Anna comes to the meeting with her first "result":
    "Marta Petrivna, bread in Kyiv in June costs 42 hryvnias."
    Marta Petrivna looks up from the phone:
    "So what? Is that a lot or a little? Do we need to change anything?"
    Anna is silent. She knows the number but cannot say what follows from it. This section is about how to turn a number into a conclusion.

---

#### 🧠 What comparison really is

A basic rule of analytics:

```text
A metric without context = 0 insight
```

```mermaid
flowchart LR
    Metric --> Compare --> Context --> Insight
```

**An everyday example.** A friend says: "I ran 5 kilometres". Is that good? For a marathon runner it is a warm-up, for a person after knee surgery it is a victory. The number is the same, and comparison gives it meaning: with yesterday, with other people, with a goal.

The same goes for Anna. Here is her "number without context":

```python
import pandas as pd

prices = pd.DataFrame({
    "date": ["2024-01-15"] * 3 + ["2024-06-15"] * 3,
    "market": ["Kyiv", "Lviv", "Kharkiv"] * 2,
    "commodity": "Rye bread",
    "price": [36.0, 34.0, 33.0, 42.0, 37.0, 41.0],
})

kyiv_june = prices.query("market == 'Kyiv' and date == '2024-06-15'")["price"].iloc[0]
print(f"Bread in Kyiv in June: {kyiv_june} UAH")
```

```text
Bread in Kyiv in June: 42.0 UAH
```

Now she adds two states: "before" (January) and "after" (June). And she takes several cities, not one:

```python
import pandas as pd

prices = pd.DataFrame({
    "date": ["2024-01-15"] * 3 + ["2024-06-15"] * 3,
    "market": ["Kyiv", "Lviv", "Kharkiv"] * 2,
    "commodity": "Rye bread",
    "price": [36.0, 34.0, 33.0, 42.0, 37.0, 41.0],
})

table = prices.pivot(index="market", columns="date", values="price")
table.columns = ["January", "June"]
table["Δ, UAH"] = table["June"] - table["January"]
table["Δ, %"] = (table["Δ, UAH"] / table["January"] * 100).round(1)
print(table)
```

```text
         January  June  Δ, UAH  Δ, %
market                              
Kharkiv     33.0  41.0     8.0  24.2
Kyiv        36.0  42.0     6.0  16.7
Lviv        34.0  37.0     3.0   8.8
```

What has changed? The same number 42 now stands next to "was 36". You can see one more thing: bread got more expensive the most not in Kyiv (+16.7%) but in Kharkiv (+24.2%), although Kyiv still has the highest price. Without comparison Anna would not have noticed this.

The same in general form:

```text
Average receipt = 50$         ❌ means nothing
Was 30$ → became 50$          ✅ there is a signal
```

```text
Insight = the difference between states
```

??? question "Check yourself"
    A neighbour boasts: "The average score in our school is 9". What one question will help you understand whether that is good or not?

    ??? success "Answer"
        "And what was it last year?" or "And in the other schools of the city?". Any question that gives a **point of reference**: time, another group, a standard.

---

#### 🔍 1. The law of relativity of data

Data is relative: the same number sounds different depending on what you compare it with.

```mermaid
flowchart TD
    Data --> ReferencePoint --> Comparison --> Insight
```

There are four types of reference points:

| Type | Question | Example for the fund |
|---|---|---|
| **time** (before → after) | "How has it changed?" | June against January |
| **group** (A vs B) | "How is it for others?" | Kyiv against Lviv |
| **standard** (benchmark) | "What is it like on average on the market?" | Kyiv against the country's average |
| **expectation** (target) | "Did we stick to the plan?" | the price against the limit in the fund's budget |

Anna checks one number, 42 hryvnias, against all four reference points:

```python
now = 42.0                                   # bread in Kyiv, June
references = {
    "time (January)":          36.0,
    "group (Lviv)":         37.0,
    "benchmark (country)":    40.0,
    "target (budget limit)": 40.0,
}
for name, base in references.items():
    print(f"{name:24} base {base:5.1f} UAH -> difference {now - base:+.1f} UAH")
```

```text
time (January)           base  36.0 UAH -> difference +6.0 UAH
group (Lviv)             base  37.0 UAH -> difference +5.0 UAH
benchmark (country)      base  40.0 UAH -> difference +2.0 UAH
target (budget limit)    base  40.0 UAH -> difference +2.0 UAH
```

Each line tells its own story. "Up 6 hryvnias in half a year" is about inflation. "5 hryvnias more expensive than Lviv" is about the regional difference. "2 hryvnias above the limit" means that the fund's budget needs revising. For Marta Petrivna the last line is the important one, because it leads to a **decision**.

```text
Without a reference point there is no analysis
```

!!! tip "The SWD principle: context first"
    Before you calculate, ask yourself: **who** will hear the conclusion and **what decision** will they make? Marta Petrivna decides how much money to set aside for parcels. So for her the best reference point is the target (the budget limit), not Lviv.

??? question "Check yourself"
    Taras says: "This month we gave out 1,200 parcels". Name three different reference points to compare this number with.

    ??? success "Answer"
        For example: last month (time), another warehouse or region (group), the fund's plan for the month (target). You can also take the number of requests: how many people asked for parcels and how many got them.

---

#### 🎯 2. Explicit comparison (Critical Skill)

An analyst **does not make** the audience calculate in their heads. If a comparison matters, it must stand right next to the number.

**An everyday example.** A weather forecast "+5° tomorrow" says little. "+5° tomorrow, 10 degrees colder than today", and you already know you need a jacket.

```text
❌ Retention = 40%
✅ Retention = 40% (was 25% last month)
```

In Python you can do this with a small function that always prints the number together with the base:

```python
def explicit(name, now, before):
    delta = now - before
    pct = delta / before * 100
    return f"{name}: {now:g} UAH (was {before:g}, {delta:+g} UAH, {pct:+.1f}%)"

print("Bad: ", "Bread in Kyiv: 42 UAH")
print("Good:", explicit("Bread in Kyiv", 42, 36))
```

```text
Bad:  Bread in Kyiv: 42 UAH
Good: Bread in Kyiv: 42 UAH (was 36, +6 UAH, +16.7%)
```

!!! warning "Percentages of percentages"
    If a share grew from 25% to 40%, that is **+15 percentage points (pp)**, but **+60%** in relative terms. Both statements are true, so always write which one you mean.

```text
Comparison must be explicit
```

!!! tip "The SWD principle: a headline with a conclusion"
    A comparison is seen best in the **headline**. Instead of "Bread prices, Kyiv" write "Bread in Kyiv got 17% more expensive in half a year". Then the audience sees the conclusion before even looking at the numbers.

---

#### 🧪 3. A/B Testing: the peak of Comparison

!!! note "📖 Story"
    The fund sends donors a monthly letter. Anna suspects that a letter with the **story of a particular family** would bring more donations than the usual report "we gave out N parcels". Taras suggests a simple solution: "Let's send the new letter this month and compare with last month!"
    Anna shakes her head. Last month there were holidays, salaries and a completely different mood. How would you then tell the effect of the letter from the effect of the calendar?

```text
today vs yesterday ≠ an experiment
```

A "before / after" comparison is affected by everything at once:

* the weather
* seasonality (holidays, salaries, the start of the school year)
* competitors (another fund started a loud campaign)

To **isolate the effect**, you need two groups at the same time:

* **Control** gets the old letter;
* **Treatment** gets the new letter.

```mermaid
flowchart LR
    Population --> RandomSplit
    RandomSplit --> GroupA
    RandomSplit --> GroupB
    GroupA --> Measure
    GroupB --> Measure
    Measure --> Compare
```

Without a control group:

```text
there is no cause-and-effect conclusion
```

**An everyday example.** You drink tea with honey and get well within a week. Did the honey help? Unknown, because a cold usually passes within a week anyway. To find out, you need a person who also caught a cold but had no honey.

```text
Only a control group lets you isolate the effect
```

---

#### 🎲 4. Randomization (the key to the truth)

And how do you split the donors into groups? Taras suggests: "The new letter for people from Kyiv, the old one for everyone else". A bad idea: if people from Kyiv donate more often anyway, we will give the letter credit that belongs to the city.

The solution is a **random** split. Then both groups will have roughly the same share of Kyiv residents, of generous and less generous donors, of newcomers and regulars. The only difference between the groups will be the letter.

```mermaid
flowchart TD
    Population --> Randomization --> EqualGroups --> FairComparison
```

Anna splits 1000 donors at random and **checks** that the groups really are similar:

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
donors = pd.DataFrame({
    "donor_id": range(1, 1001),
    "city": rng.choice(["Kyiv", "Lviv", "Kharkiv", "Odesa"], size=1000),
    "past_gifts": rng.integers(0, 10, size=1000),
})

# Randomization: each donor goes into A or B at random
donors["group"] = rng.permutation(["A: old letter"] * 500 + ["B: letter with a story"] * 500)

check = donors.groupby("group").agg(
    donors=("donor_id", "count"),
    avg_past_gifts=("past_gifts", "mean"),
    share_kyiv=("city", lambda s: (s == "Kyiv").mean()),
).round(2)
print(check)
```

```text
                        donors  avg_past_gifts  share_kyiv
group                                                     
A: old letter              500            4.50        0.25
B: letter with a story     500            4.56        0.23
```

The average number of past donations (4.50 against 4.56) and the share of Kyiv residents (25% against 23%) are almost the same. The groups are comparable, and a difference in the results can be credited to the letter.

A month later Anna calculates the result:

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
donors = pd.DataFrame({"donor_id": range(1, 1001)})
donors["group"] = rng.permutation(["A: old letter"] * 500 + ["B: letter with a story"] * 500)

# Simulate the mailing result: donations are a bit more frequent in group B
p = np.where(donors["group"].str.startswith("B"), 0.12, 0.08)
donors["donated"] = rng.random(1000) < p

result = donors.groupby("group")["donated"].agg(["count", "sum", "mean"])
result.columns = ["letters", "donations", "conversion"]
print(result.round(3))

a, b = result["conversion"]
print(f"\nEffect of letter B: {b - a:+.3f} ({(b - a) * 100:+.1f} pp)")
```

```text
                        letters  donations  conversion
group                                                 
A: old letter               500         43       0.086
B: letter with a story      500         59       0.118

Effect of letter B: +0.032 (+3.2 pp)
```

Taras is already ready to celebrate: +3.2 pp! Anna first checks whether such a difference could appear by chance:

```python
from scipy.stats import chi2_contingency

table = [[43, 500 - 43],   # A: donated / did not
         [59, 500 - 59]]   # B
chi2, p_value, dof, expected = chi2_contingency(table)
print(f"p-value = {p_value:.3f}")
```

```text
p-value = 0.117
```

A p-value of 0.117 means that a difference of this size would quite often appear by chance, even if the letters did not differ at all. So the honest conclusion for Marta Petrivna sounds like this: "The new letter **seems** to work better (+3 pp), but 1000 donors are too few to be sure. I suggest repeating the test on all 5000 donors".

```text
Randomization = protection against bias
```

??? question "Check yourself"
    Why can't you split the donors like this: "those who opened the last letter get the new one; those who did not get the old one"?

    ??? success "Answer"
        Because the groups would be different even before the experiment: people who open letters are generally more active and donate more often. The effect of the letter would be mixed with the difference between people. The split must be **random**.

---

#### 📊 5. Benchmarking (the business level)

Benchmarking is comparing similar objects with each other to find the **best state** and understand what to aim for.

```mermaid
flowchart LR
    EntityA --> Compare --> EntityB
    Compare --> Performance
```

Typical examples:

* delivery speed between warehouses;
* lending decisions between bank branches;
* reviews between products.

The fund has three warehouses. Marta Petrivna asks why people in some regions complain about long waiting and in others they don't:

```python
import pandas as pd

deliveries = pd.DataFrame({
    "warehouse": ["Lviv", "Lviv", "Lviv", "Dnipro", "Dnipro", "Dnipro", "Kyiv", "Kyiv"],
    "days":      [2, 3, 2, 5, 4, 6, 3, 3],
})

bench = deliveries.groupby("warehouse")["days"].mean().round(1).sort_values()
best = bench.min()
print(bench)
print()
print((bench / best).round(2).rename("times slower than the best"))
```

```text
warehouse
Lviv      2.3
Kyiv      3.0
Dnipro    5.0
Name: days, dtype: float64

warehouse
Lviv      1.00
Kyiv      1.30
Dnipro    2.17
Name: times slower than the best, dtype: float64
```

Lviv is the benchmark: 2.3 days. Dnipro is more than twice as slow. The conclusion is not "Dnipro is bad" but a question: **what does Lviv do differently?** Maybe there are more volunteers with cars there, or the warehouse is closer to the highway. This is how benchmarking tells you where to look for improvements.

```text
Benchmarking = the search for a better state
```

---

#### 🔗 6. Grouping + Comparison = the core of analytics

These two patterns work together: grouping creates **structure** (splits the data into segments), and comparison gives **meaning** (shows how the segments differ).

```mermaid
flowchart TD
    Data --> Grouping --> Segments --> Comparison --> Insight
```

```python
import pandas as pd

june = pd.DataFrame({
    "market":    ["Kyiv", "Kyiv", "Lviv", "Lviv", "Kharkiv", "Kharkiv", "Odesa", "Chernivtsi"],
    "commodity": "Rye bread",
    "price":     [42.0, 43.0, 37.0, 36.0, 41.0, 40.0, 39.0, 35.0],
})

by_market = june.groupby("market")["price"].mean()        # grouping: structure
national = june["price"].mean()                            # baseline
compare = (by_market - national).round(1).sort_values()    # comparison: meaning
print(f"Average price over all records: {national:.1f} UAH\n")
print(compare.rename("deviation from the average, UAH"))
```

```text
Average price over all records: 39.1 UAH

market
Chernivtsi   -4.1
Lviv         -2.6
Odesa        -0.1
Kharkiv       1.4
Kyiv          3.4
Name: deviation from the average, UAH, dtype: float64
```

The two steps in the code match the two patterns: `groupby` builds segments, subtracting `national` compares them with the base. You see at once that Kyiv is 3.4 hryvnias more expensive than average, and Chernivtsi is 4.1 hryvnias cheaper.

```text
Without grouping there is nothing to compare
Without comparison there is no conclusion
```

---

#### ⚠️ 7. Typical mistakes

**❌ 1. No base.** "We gave out 1200 parcels": without comparing with the plan or last month it is just a number.

**❌ 2. The wrong baseline.** Comparing prices in Kyiv with prices in a village, or winter ice cream sales with summer ones, means taking the wrong group. There will be a difference, but it will explain nothing.

**❌ 3. Mixing contexts.** Different periods, different conditions, different units: bread "per loaf" and "per kg" in one table.

**❌ 4. Simpson's Paradox.** The most treacherous mistake: **aggregated data can show the opposite of what happens in each group**.

!!! note "📖 Story"
    Marta Petrivna wants to reward the warehouse that delivers parcels on time most often. Anna calculates the overall percentage:

```python
import pandas as pd

sets = pd.DataFrame({
    "warehouse": ["Lviv", "Lviv", "Dnipro", "Dnipro"],
    "route":     ["city", "frontline villages", "city", "frontline villages"],
    "sent":      [900, 100, 200, 800],
    "on_time":   [810, 50, 190, 480],
})

total = sets.groupby("warehouse")[["sent", "on_time"]].sum()
print("In total:")
print((total["on_time"] / total["sent"]).round(2))

print("\nBy route:")
by_route = sets.set_index(["route", "warehouse"])
print((by_route["on_time"] / by_route["sent"]).round(2).unstack())
```

```text
In total:
warehouse
Dnipro    0.67
Lviv      0.86
dtype: float64

By route:
warehouse           Dnipro  Lviv
route                           
city                  0.95   0.9
frontline villages    0.60   0.5
```

"In total" Lviv looks better (86% against 67%). But **on each route separately** Dnipro is better: 95% against 90% in cities and 60% against 50% in frontline villages. How is that possible?

The point is that the warehouses have different tasks. Lviv takes 90% of its parcels to the city, where it is easy to deliver on time. Dnipro takes 80% of its parcels to frontline villages, where it is hard. Dnipro's overall percentage is pulled down not by poor work but by a **hard mix of routes**.

**An everyday example.** Teacher A gives high average scores because that teacher has weak classes and easy tests. Teacher B has strong classes but gives olympiad problems. Comparing their "overall averages" is unfair: first you need to split the students by level.

!!! warning "The rule"
    If the groups have a different composition, compare **inside homogeneous segments**, not only "in total".

```text
Comparison can both reveal the truth and break it
```

??? question "Check yourself"
    Why is the conclusion "Lviv works better", based on the overall percentage, wrong?

    ??? success "Answer"
        Because the warehouses serve different routes in different proportions. The overall percentage mixes the quality of work with which routes the warehouse got. On each route separately Dnipro is better.

---

#### 🔬 8. Comparison as a difference operator

In mathematics any comparison comes down to a difference:

```text
Δ = new - old
```

```mermaid
flowchart LR
    State1 --> Difference --> State2
```

You can measure a difference in three ways:

* **absolute**: "+6 hryvnias", handy when the scale is the same;
* **relative (%)**: "+16.7%", lets you compare cheap bread with expensive oil;
* **logarithmic**: `log(new / old)`, handy for long growth series, because the changes can simply be added.

```python
import numpy as np

old, new = 36.0, 42.0
print(f"Absolute difference:    {new - old:+.1f} UAH")
print(f"Relative difference:    {(new - old) / old * 100:+.1f}%")
print(f"Logarithmic difference: {np.log(new / old):+.3f}")

# Why the logarithm is handy: +50% and then -50% do not bring you back
p = 40.0
up, down = p * 1.5, p * 1.5 * 0.5
print(f"\n40 -> +50% -> {up:.0f} -> -50% -> {down:.0f} UAH")
print(f"log: {np.log(up / p):+.3f} and {np.log(down / up):+.3f} -> sum {np.log(down / p):+.3f}")
```

```text
Absolute difference:    +6.0 UAH
Relative difference:    +16.7%
Logarithmic difference: +0.154

40 -> +50% -> 60 -> -50% -> 30 UAH
log: +0.405 and -0.693 -> sum -0.288
```

The second part of the output shows the percentage trap: +50% and then −50% do not bring the price back to 40 hryvnias, they give 30. Logarithmic changes **add up** (+0.405 − 0.693 = −0.288 = log(30/40)), which is why they are used for inflation, exchange rates and prices over many years.

```text
All analytics = the analysis of differences
```

---

#### 🎨 9. How to show a comparison: "before → after"

!!! note "📖 Story"
    Anna already knows the conclusion: bread in Kharkiv got more expensive the most. First she shows Marta Petrivna a bar chart with ten coloured bars (two months × five cities) and a legend. Marta Petrivna squints for a long time: "And what is the main thing here?"
    Then Anna redraws the chart following the principles of *Storytelling with Data*.

A **slopegraph** works well for comparing two states (before → after): each city is one line from "January" to "June". The slope shows at once where the price grew more.

```python
import matplotlib.pyplot as plt
import pandas as pd

table = pd.DataFrame(
    {"January": [36.0, 34.0, 33.0, 35.0, 32.0],
     "June": [42.0, 37.0, 41.0, 38.0, 34.0]},
    index=["Kyiv", "Lviv", "Kharkiv", "Odesa", "Chernivtsi"],
)
focus = "Kharkiv"

fig, ax = plt.subplots(figsize=(6, 4))
for market, row in table.iterrows():
    color = "tab:red" if market == focus else "lightgray"   # one accent, the rest is context
    width = 2.5 if market == focus else 1.2
    ax.plot([0, 1], [row["January"], row["June"]], color=color, linewidth=width, marker="o")
    ax.text(1.04, row["June"], f"{market} {row['June']:g}", color=color, va="center")
    ax.text(-0.04, row["January"], f"{row['January']:g}", color=color, va="center", ha="right")

ax.set_xticks([0, 1], ["January", "June"])
ax.set_yticks([])                                   # remove the clutter: we do not need the Y axis
for side in ["top", "right", "left"]:
    ax.spines[side].set_visible(False)
ax.set_title("Bread in Kharkiv rose the most: +24%", loc="left")
plt.tight_layout()
plt.show()
print((table["June"] / table["January"] - 1).mul(100).round(1).sort_values(ascending=False))
```

```text
Kharkiv       24.2
Kyiv          16.7
Lviv           8.8
Odesa          8.6
Chernivtsi     6.2
dtype: float64
```

What we see on the chart: four grey lines and one red one (Kharkiv), which goes up most steeply. The eye catches the red colour first, and the headline already says what it means.

Three SWD principles are used here:

1. **Focus attention**: grey for context, **one** accent colour for the main thing (a preattentive attribute: you notice colour before you have time to think).
2. **Remove the clutter**: no legend (the labels stand next to the lines), no Y axis and no extra frame lines, because the numbers are already written next to the points.
3. **A headline with a conclusion**: "Bread in Kharkiv rose the most: +24%" instead of "Bread prices by city".

!!! tip "Big Idea for Marta Petrivna"
    "Bread in Kharkiv is getting more expensive faster than anywhere in the country (+24% in half a year), so the next batch of parcels should go there first, with a budget 25% bigger".

??? question "Check yourself"
    You need to show how the price of buckwheat changed in 6 cities between 2022 and 2024, and to stress that only in Odesa it went down. Which chart and which colours will you choose?

    ??? success "Answer"
        A slopegraph (two points per line: 2022 → 2024). All cities in grey, Odesa highlighted in one bright colour. A headline with a conclusion, for example: "Buckwheat got cheaper only in Odesa".

---

#### 🧾 Summary

An analyst does not stop at "I'm looking at the value". The analyst asks:

```text
What do I compare it with?
What is the baseline?
What is the difference?
```

```mermaid
flowchart LR
    Data --> Grouping --> Comparison --> Insight --> Decision
```

| Pattern | Role |
|---|---|
| filtering | focus |
| aggregation | compression |
| grouping | structure |
| **comparison** | **meaning** |

```text
Comparison is the mechanism that creates meaning
```

At the start of the section Anna brought one number to the meeting. Now she brings a conclusion and a decision: "Bread in Kharkiv got 24% more expensive, the most in the country. I suggest taking parcels there first".


### 📉 3.5. Time Analysis

!!! note "📖 Story"
    July. Taras drops in on Anna with his laptop: “Milk is getting cheaper! Minus nine per cent since March. Maybe we should buy less milk for the food packages and move the money to buckwheat?”
    Marta Petrivna wants an answer by the evening. Anna looks at Taras's numbers. They are correct. But the conclusion, as it turns out, is wrong. This whole section is about why.

```mermaid
flowchart LR
    Time --> Trend
    Time --> Seasonality
    Time --> Lags
```

Time Analysis asks three questions about any series of data:

* **Trend**: where is it heading in the long run?
* **Seasonality**: what repeats on a schedule?
* **Lags**: how much does “today” depend on “yesterday”?

---

#### 🧠 The architecture of time

Time is not just one more column like `market` or `commodity`.

```text
Time is a dimension that destroys the independence of data
```

**A simple example.** Take the heights of 30 random schoolchildren: Olia's height tells you nothing about Petro's height. The observations are independent. Now take the height of *one* Petro every year from age 6 to 16. His height at 12 is almost completely determined by his height at 11. Every next value “remembers” the previous one.

```mermaid
flowchart LR
    State_t-1 --> State_t --> State_t+1
```

Prices behave just like Petro's height. Let's look at a week of bread prices in Kharkiv:

```python
import pandas as pd

bread = pd.Series(
    [32.0, 32.5, 32.4, 33.1, 33.0, 33.8, 34.2],
    index=pd.date_range("2024-03-01", periods=7, freq="D"),
    name="price",
)
df = pd.DataFrame({"price": bread})
df["yesterday"] = bread.shift(1)                       # the series shifted by 1 day
df["change_uah"] = bread.diff()                        # today − yesterday
df["change_%"] = (bread.pct_change() * 100).round(1)   # the same in per cent
print(df)
print()
print("Correlation “today ↔ yesterday”:", round(bread.autocorr(lag=1), 2))
```

```text
            price  yesterday  change_uah  change_%
2024-03-01   32.0        NaN         NaN       NaN
2024-03-02   32.5       32.0         0.5       1.6
2024-03-03   32.4       32.5        -0.1      -0.3
2024-03-04   33.1       32.4         0.7       2.2
2024-03-05   33.0       33.1        -0.1      -0.3
2024-03-06   33.8       33.0         0.8       2.4
2024-03-07   34.2       33.8         0.4       1.2

Correlation “today ↔ yesterday”: 0.84
```

Three tools you will need throughout this section:

* `shift(k)`: “what was there k steps ago”. The first row is `NaN`, because the data has no “yesterday” for 1 March;
* `diff()`: the absolute change;
* `pct_change()`: the relative change (a fraction; we multiply by 100 to get %).

Today's price is very similar to yesterday's (correlation 0.84): the series **has a memory**.

#### ⚠️ Why this is critical

Most classic statistical methods assume:

```text
observations are independent
```

For time series this is **not true**. If you shuffle the rows of an ordinary table, nothing breaks. If you shuffle the rows of a time series, the whole meaning of the data is gone.

```text
Data in time is dependent. The past influences the future.
```

??? question "Check yourself"
    Why does the `change_%` column show `NaN`, not 0, in the `2024-03-01` row?

    ??? success "Answer"
        The first day has no previous value, so there is nothing to compare with. A 0 would mean “the price did not change”, and that is a different statement. `NaN` honestly says “unknown”.

---

#### 🔬 1. Time Analysis = the dynamics of a system

```mermaid
flowchart TD
    System --> Time --> Evolution --> Pattern
```

A single snapshot (“bread in Kharkiv costs UAH 34”) is a photograph. A time series is a film: you can see **change**, **development**, **evolution**. Only in a film can you see that one thing happened first and another came after.

```text
Without time there is no causality
```

A cause always comes before its effect. So you cannot even honestly ask “why did bread get more expensive?” without a time axis.

##### The first step: bring time to one scale with `resample`

!!! note "📖 Story"
    Taras has brought four months of daily bread prices from volunteers in Kharkiv. Different sellers, different days: the chart jumps like a cardiogram. Marta Petrivna asks a simple thing: “Is bread getting more expensive or not?”

**A simple example.** If you write down your weight every morning, the numbers jump by half a kilogram because of water and breakfast. The average weight for a month shows what is really going on.

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
days = pd.date_range("2024-01-01", "2024-04-30", freq="D")
# the price grows slowly + daily “jumps” from different sellers
price = 32 + 0.03 * np.arange(len(days)) + rng.normal(0, 1.2, len(days))
bread = pd.Series(price.round(2), index=days, name="price")

print("The first days are chaos:")
print(bread.head(6).to_string())
print()
print("Average price per month (month end, 'ME'):")
print(bread.resample("ME").mean().round(2).to_string())
print()
print("The same, but labelled with the month start ('MS'):")
print(bread.resample("MS").mean().round(2).to_string())
```

```text
The first days are chaos:
2024-01-01    32.37
2024-01-02    30.78
2024-01-03    32.96
2024-01-04    33.22
2024-01-05    29.78
2024-01-06    30.59
Freq: D

Average price per month (month end, 'ME'):
2024-01-31    32.55
2024-02-29    33.40
2024-03-31    34.16
2024-04-30    34.77
Freq: ME

The same, but labelled with the month start ('MS'):
2024-01-01    32.55
2024-02-01    33.40
2024-03-01    34.16
2024-04-01    34.77
Freq: MS
```

`resample` is a `groupby`, but over stretches of time: split into months → calculate the mean → put back together. `"ME"` and `"MS"` give **the same numbers**; only the date label differs (month end or month start). In pandas 3 the old name `"M"` no longer works, so write `"ME"`. Other useful frequencies: `"D"` (day), `"W"` (week), `"QE"` (quarter), `"YS"` (year, labelled at its start).

Now the answer for Marta fits in one sentence: **“Yes, bread in Kharkiv is getting more expensive, by about a hryvnia every month”**.

??? question "Check yourself"
    Why are the numbers in `"ME"` and `"MS"` the same?

    ??? success "Answer"
        Both options group the same days of one calendar month. Only the date used to label the group differs.

---

#### 📈 2. Trend

A **trend** is the long-term direction of movement: up, down or sideways.

```mermaid
flowchart LR
    Time --> Increasing
    Time --> Decreasing
```

Examples from life: demand for generators ↑ (winter 2022), average temperature ↑, the water level in a river in summer ↓, the price of bread ↑.

**A simple example.** A pupil's daily marks jump: 7, 10, 6, 9, 8. To see whether the pupil is “growing”, the teacher looks at the average for the last few weeks. It creeps smoothly.

This is how a **moving average** (`rolling`) works: for every day, the mean of the last N days.

```python
# bread: the daily prices from the previous example
view = pd.DataFrame({
    "price": bread,
    "rolling_7d": bread.rolling(7).mean().round(2),
})
print(view.iloc[4:10])
print()
print("Spread of daily prices (std):", round(view["price"].std(), 2))
print("Spread of the moving average:", round(view["rolling_7d"].std(), 2))
```

```text
            price  rolling_7d
2024-01-05  29.78         NaN
2024-01-06  30.59         NaN
2024-01-07  32.33       31.72
2024-01-08  31.83       31.64
2024-01-09  32.22       31.85
2024-01-10  31.25       31.60

Spread of daily prices (std): 1.31
Spread of the moving average: 0.91
```

The first 6 days are `NaN`: to calculate a 7-day mean you need 7 days. The spread of the moving average is smaller: the noise is smoothed out and the movement remains.

`resample` and `rolling` differ like this:

| | `resample("ME")` | `rolling(7)` |
|---|---|---|
| Number of points | fewer (1 per month) | as many as before |
| Windows | do not overlap | slide and overlap |
| What for | change the time scale | smooth, see the trend |

##### 🧠 The problem: a trend hides other patterns

A strong trend “shouts over” everything else. If prices grow by 8% every year, you will not notice on the chart that they drop a little every summer.

##### 🔧 The solution: detrending

```mermaid
flowchart LR
    Data --> RemoveTrend --> Residual
```

We remove the trend (subtract the moving average) and look at the **residual**: what happens “on top of” the overall movement. Details are in point 5 (decomposing the series).

```text
A trend is a global signal, but not the whole truth
```

??? question "Check yourself"
    Why are the first six values `NaN` in `rolling(7)`, while `resample("ME")` has no empty rows?

    ??? success "Answer"
        `rolling(7)` waits until a full window of 7 values has built up. `resample` groups whatever there is in each month, and every month has days.

---

#### 🔁 3. Seasonality

**Seasonality** means regular repetition with a known period: a day, a week, a year.

```mermaid
flowchart LR
    Cycle --> Repeat --> Pattern
```

Examples: ice cream sales ↑ in summer, website traffic ↓ at weekends, floods on the Dniester in spring, queues at the supermarket ↑ on Friday evening.

**A mental model: “the heartbeat of the system”.** A pulse of 120 in a person who is running is not an illness but a normal rhythm for running. Milk getting cheaper in summer is the same: cows give more milk on pasture, supply grows, the price falls. Every year.

Let's go back to Taras. Here are milk prices (UAH per litre) for three years. We use this data until the end of the section:

```python
import pandas as pd

milk = pd.Series(
    [38.0, 38.5, 38.0, 37.0, 35.5, 34.5, 34.0, 34.5, 36.0, 37.5, 39.0, 40.0,   # 2023
     41.0, 41.8, 41.0, 40.2, 38.6, 37.5, 37.0, 37.8, 39.1, 40.4, 42.1, 43.2,   # 2024
     44.0, 44.6, 44.1, 43.0, 41.5, 40.6, 40.0, 40.7, 42.2, 43.6, 45.0, 46.3],  # 2025
    index=pd.date_range("2023-01-01", periods=36, freq="MS"),
    name="milk",
)

# A “month × year” table: this way seasonality is visible at once
table = milk.groupby([milk.index.month, milk.index.year]).mean().unstack()
table.index.name = "month"
print(table)
print()
by_month = milk.groupby(milk.index.month).mean().round(1)
print("Cheapest month:", by_month.idxmin(), "→", by_month.min(), "UAH")
print("Most expensive month:", by_month.idxmax(), "→", by_month.max(), "UAH")
```

```text
       2023  2024  2025
month                  
1      38.0  41.0  44.0
2      38.5  41.8  44.6
3      38.0  41.0  44.1
4      37.0  40.2  43.0
5      35.5  38.6  41.5
6      34.5  37.5  40.6
7      34.0  37.0  40.0
8      34.5  37.8  40.7
9      36.0  39.1  42.2
10     37.5  40.4  43.6
11     39.0  42.1  45.0
12     40.0  43.2  46.3

Cheapest month: 7 → 37.0 UAH
Most expensive month: 12 → 43.2 UAH
```

Read the table in two ways. **Down a column** you see the season: every year there is a “dip” in July and a peak in December. **Right along a row** you see the trend: every month is more expensive than the same month a year before.

##### ⚠️ Critical: seasonality ≠ anomaly

Now comes the climax of the story. Taras compared July with March. Anna compares July with **July**:

```python
mar, jul = milk["2025-03-01"], milk["2025-07-01"]
jul_last_year = milk["2024-07-01"]
print(f"March 2025: {mar} → July 2025: {jul} UAH/l")
print(f"Change over 4 months:    {(jul / mar - 1) * 100:+.1f}%  ← “milk is getting cheaper!”")
print(f"July 2025 vs July 2024:  {(jul / jul_last_year - 1) * 100:+.1f}%  ← in fact it is getting dearer")
print()
yoy = (milk.pct_change(12) * 100).round(1).dropna()   # 12 steps = a year ago
print("Year on year, % (last 6 months):")
print(yoy.tail(6).to_string())
```

```text
March 2025: 44.1 → July 2025: 40.0 UAH/l
Change over 4 months:    -9.3%  ← “milk is getting cheaper!”
July 2025 vs July 2024:  +8.1%  ← in fact it is getting dearer

Year on year, % (last 6 months):
2025-07-01    8.1
2025-08-01    7.7
2025-09-01    7.9
2025-10-01    7.9
2025-11-01    6.9
2025-12-01    7.2
Freq: MS
```

Both numbers are correct, but they answer different questions. “−9.3% since March” is the season, that is, the usual summer price drop. “+8.1% year on year” (YoY) is the trend, and it is not good news.

On monthly data, `pct_change(12)` compares each month with the same month a year earlier, so the season “cancels out” by itself. This is the simplest and most common way to stay out of the seasonality trap.

!!! tip "The Big Idea for Marta Petrivna"
    **“Milk is not getting cheaper: it is always cheaper in summer, and year on year the price has grown by 8%. We do not cut purchases. On the contrary, we add 8% to the winter budget.”**
    One sentence: a position (do not cut) and what is at stake (the winter budget).

Knowing the seasonality lets you:

* tell a cycle from a problem;
* avoid false alarms: “sales fell in August!” But they fall every August.

```text
Seasonality is the normal behaviour of a system
```

??? question "Check yourself"
    You have **daily** data on visits to the fund's website, with weekly seasonality (fewer visitors at weekends). Which `k` in `pct_change(k)` removes this effect?

    ??? success "Answer"
        `k=7`: each day is compared with the same weekday a week earlier (Saturday with Saturday).

---

#### 🔗 4. Lags / autocorrelation

A **lag** is dependence on the past: the value now is linked to the value k steps ago.

```mermaid
flowchart LR
    X_t-1 --> X_t
    X_t-2 --> X_t
```

```text
The system has a memory
```

**Simple examples:**

* yesterday's downpour → today's water level in the river (a lag of 1 day);
* more expensive fuel → more expensive bread a few weeks later (logistics costs do not rise at once);
* sales yesterday → sales today.

**Autocorrelation** measures how similar a series is to itself shifted by k:

```text
corr(X_t, X_t-k)
```

In pandas it is a single method, `autocorr(lag=k)`:

```python
# milk: the milk prices from point 3
for k in [1, 6, 12]:
    print(f"lag={k:>2}: corr(X_t, X_t-{k}) = {milk.autocorr(lag=k):+.2f}")
```

```text
lag= 1: corr(X_t, X_t-1) = +0.94
lag= 6: corr(X_t, X_t-6) = +0.11
lag=12: corr(X_t, X_t-12) = +1.00
```

How to read the result:

* **lag 1 = 0.94**: this month's price is very similar to last month's. The series has a strong memory;
* **lag 6 = 0.11**: half a year ago it was the opposite season (winter ↔ summer), so the similarity has almost disappeared;
* **lag 12 ≈ 1.00**: after a year the season repeats. Our toy data repeats almost perfectly; on real data the value will be lower, but a peak at lag 12 is a classic sign of **yearly seasonality**.

```text
The past is a predictor of the future
```

But be careful: any series with a strong trend has high autocorrelation at small lags, simply because “tomorrow is higher than yesterday”. High autocorrelation does not yet mean that you have found a deep regularity.

??? question "Check yourself"
    At which lag would you look for an autocorrelation peak if you suspect **weekly** seasonality in daily data?

    ??? success "Answer"
        At lag 7 (and its multiples: 14, 21…).

---

#### ⚙️ 5. Decomposition of a time series

A time series can be split into components, like a chord into separate notes:

```mermaid
flowchart TD
    Data --> Trend
    Data --> Seasonality
    Data --> Noise
```

```text
Data = Trend + Seasonality + Noise
```

Let's do it by hand, in four steps, so that you can see there is no magic inside:

```python
# milk: the milk prices from point 3
trend = milk.rolling(12, center=True).mean()       # 1) the slow component
detrended = milk - trend                            # 2) removed the trend
seasonal = detrended.groupby(milk.index.month).transform("mean")  # 3) the typical “tilt” of a month
noise = milk - trend - seasonal                     # 4) what is left

parts = pd.DataFrame(
    {"data": milk, "trend": trend, "season": seasonal, "noise": noise}
).round(2)
print(parts.loc["2024-01":"2024-07"])
print()
print("Largest |noise|, UAH:", round(noise.abs().max(), 2))
```

```text
            data  trend  season  noise
2024-01-01  41.0  38.43    2.56   0.01
2024-02-01  41.8  38.68    3.01   0.11
2024-03-01  41.0  38.95    2.10  -0.05
2024-04-01  40.2  39.21    0.90   0.10
2024-05-01  38.6  39.45   -0.91   0.06
2024-06-01  37.5  39.71   -2.16  -0.05
2024-07-01  37.0  39.98   -2.94  -0.04
```

```text
Largest |noise|, UAH: 0.11
```

Take July 2024: 37.0 = 39.98 (trend) − 2.94 (July is usually about UAH 3 cheaper) − 0.04 (noise). Now you can see that “milk at UAH 37 in July” is a completely normal price.

Here we used everything we already know: `rolling` for the trend (step 2 is the detrending from point 2), `groupby` by month for the season, and what remains is noise. If the noise suddenly jumps to UAH 3, that is already an **anomaly** worth investigating (see 2.7).

!!! info "Going deeper"
    In the `statsmodels` library one function does this: `seasonal_decompose(milk, model="additive", period=12)`. If the seasonal swings grow together with the level (for example, ±10% of the price rather than ±3 UAH), use `model="multiplicative"`: `Data = Trend × Seasonality × Noise`.

```text
A time series is a sum of patterns
```

??? question "Check yourself"
    Why is `trend` `NaN` at the edges of the series (the first six months and the last five)?

    ??? success "Answer"
        A centred 12-month window needs data both before and after the point. At the edges of the series one of the sides is missing. The window is even, so it has no middle: it takes six months before the point and five after it.

---

#### 🔮 6. Time → Prediction

```mermaid
flowchart LR
    Past --> Pattern --> Model --> Future
```

If you know the **trend** (where it is heading), the **seasonality** (what repeats) and the **lags** (how the past pulls the present), you can already estimate the future.

**A simple example.** A weather forecaster does not know the future, but knows that January is usually cold (season), that winters have been milder in recent years (trend) and that today it is freezing, so tomorrow will most likely be too (lag). This is enough for a decent forecast.

For Marta, Anna can make a rough “back of a napkin” forecast for December 2026: December 2025 (UAH 46.3) + a yearly trend of about 7–8% ≈ **UAH 50 per litre**. This is already predictive analytics (level 1.3), and remember: it is a probability, not a guarantee.

```text
Time makes data predictable
```

---

#### ⚠️ 7. Typical mistakes

##### ❌ 1. Ignoring time

Calculating `milk.mean()` over three years and saying “milk costs UAH 40” is like averaging Petro's height from age 6 to 16. There is a number, but there is no answer in it: the price was moving all the time. You cannot analyse a time series like an ordinary table (treating it as tabular data).

##### ❌ 2. Ignoring seasonality

False anomalies are Taras's story: “−9% since March!”. Compare year on year, or remove the season first.

##### ❌ 3. Leakage (the future leaking in)

The sneakiest mistake: the model “peeks” at data that did not yet exist at the time of the forecast.

```python
df = pd.DataFrame({"actual": milk})
# ❌ “peeks” into the future: the window is centred and takes the next month too
df["leak"] = milk.rolling(3, center=True).mean()
# ✅ an honest forecast: only what was already known before this month
df["forecast"] = milk.shift(1).rolling(3).mean()
df = df.round(2).loc["2025-08":"2025-12"]
print(df)
print()
err = (df["actual"] - df["forecast"]).abs().mean()
err_leak = (df["actual"] - df["leak"]).abs().mean()
print(f"Error of the honest forecast: {err:.2f} UAH")
print(f"Error “with peeking”: {err_leak:.2f} UAH  ← too good to be true")
```

```text
            actual   leak  forecast
2025-08-01    40.7  40.97     40.70
2025-09-01    42.2  42.17     40.43
2025-10-01    43.6  43.60     40.97
2025-11-01    45.0  44.97     42.17
2025-12-01    46.3    NaN     43.60

Error of the honest forecast: 1.99 UAH
Error “with peeking”: 0.08 UAH  ← too good to be true
```

The “forecast” with peeking looks brilliant, but in real life it is impossible: in September you do not yet know the October price. Notice that for December 2025 the leak version could not say anything at all: there is no future left to peek into. The rule: **`shift(1)` before `rolling`** when you build features for a forecast. And test a model on data later than the data you built it on (do not shuffle the rows randomly).

##### ❌ 4. The wrong lag

If fuel affects bread after 3–4 weeks and you look for a link “on the same day”, the correlation will be weak, and you will wrongly decide that there is no link. Check several lags (`autocorr`, correlation with `shift(k)`) before you draw a conclusion.

```text
Time series are easy to break
```

??? question "Check yourself"
    A volunteer builds a “forecast” of tomorrow's price as the average of yesterday, today and tomorrow. What is wrong?

    ??? success "Answer"
        It is leakage: the forecast uses tomorrow's price, which you do not know yet. The honest version is the average of the last days that have already passed: `price.shift(1).rolling(3).mean()`.

---

#### 📊 On real data: rye bread in Ukraine

The same tools, `resample` and `pct_change`, on the WFP data from this book:

```python
import pandas as pd

df = pd.read_csv("data/wfp_food_prices_ukr.csv", parse_dates=["date"])
rye = df.query("commodity == 'Bread (rye)' and market != 'National Average'")

monthly = rye.set_index("date")["price"].resample("MS").mean()   # mean over markets
yearly = monthly.resample("YS").mean()
yoy = (yearly.pct_change() * 100).round(1)

print("Rye bread, average price over markets, UAH per loaf:")
print(pd.DataFrame({"price": yearly.round(2), "year on year, %": yoy}).loc["2019":])
```

```text
Rye bread, average price over markets, UAH per loaf:
            price  year on year, %
date                              
2019-01-01  19.48              9.3
2020-01-01  20.90              7.3
2021-01-01  24.40             16.7
2022-01-01  31.63             29.6
2023-01-01  34.95             10.5
2024-01-01  38.81             11.1
2025-01-01  49.51             27.6
2026-01-01  54.32              9.7
```

You can see two sharp jumps: 2022 (+29.6%) and 2025 (+27.6%). And the “modest” +9.7% in 2026 is a trap: the file has only January–August 2026, so the year is incomplete. Comparing an incomplete year with full ones is the same mistake Taras made with March and July. It is fairer to compare January–August 2026 with January–August 2025. One more warning: the set of markets changes over the years (see [“Data analysis with pandas”](../intro_pandas.md)).

##### How to show this to Marta Petrivna

A table is for searching (exploratory). Marta needs one chart with one conclusion (explanatory). For time, a **line** works best. The principles from “Storytelling with Data”: the context in grey, the main thing in one colour, the title is the conclusion, remove the extra borders.

```python
import matplotlib.pyplot as plt

trend = milk.rolling(12, center=True).mean()

fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(milk.index, milk, color="lightgray", label="price each month")    # context
ax.plot(trend.index, trend, color="tab:blue", linewidth=3, label="trend")  # the main thing
ax.set_title("Milk rises ~8% a year; the summer drop is the season, not a turnaround",
             loc="left")
ax.set_ylabel("UAH/l")
ax.spines[["top", "right"]].set_visible(False)   # removed the extra borders
ax.legend(frameon=False)
plt.show()
```

The eye first falls on the thick blue trend line creeping upwards, while the grey “saw” of the seasons stays in the background. The title already tells Marta what to think, so she does not have to decode the chart herself. Compare it with the title “Milk price 2023–2025”: it describes but claims nothing.

---

#### 🧠 8. How an analyst thinks

```mermaid
flowchart TD
    System --> Time --> State --> Change --> Pattern
```

An analyst does not say “I am looking at values”. They ask:

```text
How does the system change over time?  → trend (rolling, resample)
What repeats?                          → seasonality (groupby by month, pct_change(12))
What depends on the past?              → lags (shift, autocorr)
What am I comparing with?              → the same period last year, not “a month ago”
Am I peeking into the future?          → shift before rolling
```

---

#### 🚀 Summary

```mermaid
flowchart LR
    Time --> Trend
    Time --> Seasonality
    Time --> Lags
    Trend --> Insight
    Seasonality --> Insight
    Lags --> Insight
```

Taras had the right numbers and the wrong conclusion, because he compared July with March. Anna split the series into trend and season, compared year on year and brought Marta one sentence she could take to the budget.

The place of time among the patterns:

* aggregation = compression
* filtering = focus
* grouping = structure
* comparison = meaning
* **time = the dynamics of a system**

```text
Time turns data into a process
```

| Task | pandas |
|---|---|
| change the time scale | `resample("ME" / "MS" / "W" / "QE" / "YS")` |
| smooth the noise, see the trend | `rolling(n).mean()` |
| change from the previous value / from last year | `diff()`, `pct_change()`, `pct_change(12)` |
| the value k steps ago | `shift(k)` |
| the memory of a series | `autocorr(lag=k)` |
| the seasonal profile | `groupby(index.month).mean()` |

___

### 🌍 3.6. Spatial Analysis

Spatial data → maps → clusters.

!!! note "📖 Story"
    Marta Petrivna is preparing next month's delivery plan: “Anna, we have one warehouse in Vinnytsia and very few vans. Where is bread the most expensive, and where can we get to fastest?” Anna opens the table of prices for six markets and realizes that the main thing is missing: **where** these markets are.

---

#### 🧠 The architecture of space

Data almost never exists in a vacuum. Every row about a price was once a **place**: a market on a particular street of a particular city, with roads, warehouses and a front line nearby. Data is always tied to:

- coordinates;
- geography;
- the physical environment.

A simple example without code: you are looking for a flat and see a list: “UAH 12,000, UAH 15,000, UAH 9,000”. Until you open a map, these prices tell you little. On the map you see at once that the expensive flats are near the metro and the cheap ones are on the outskirts. The map added no new numbers. It showed the **cause** that was hidden in the table.

#### 🧬 The basic model

```mermaid
flowchart LR
    Reality --> Location
    Location --> SpatialData
    SpatialData --> Map
    Map --> Pattern
```

#### 🧠 The key idea

```text
Space is a hidden factor that explains behaviour
```

---

#### 🔬 1. Space as a dimension of the system

In tabular data, space is “hidden”: a city is written simply as text. Anna sorts the prices of rye bread:

```python
import pandas as pd

markets = pd.DataFrame({
    "market": ["Kyiv", "Lviv", "Kharkiv", "Odesa", "Dnipro", "Chernivtsi"],
    "lat":    [50.45, 49.84, 49.99, 46.48, 48.46, 48.29],
    "lon":    [30.52, 24.03, 36.23, 30.73, 35.05, 25.94],
    "price":  [38, 34, 44, 39, 42, 33],   # rye bread, UAH per loaf
})

print(markets.sort_values("price")[["market", "price"]].to_string(index=False))
```

```text
    market  price
Chernivtsi     33
      Lviv     34
      Kyiv     38
     Odesa     39
    Dnipro     42
   Kharkiv     44
```

It looks like an ordinary list of numbers, from 33 to 44, in no visible order. Now Anna uses the coordinates. The longitude (`lon`) shows how far east a city is. Let's give each market a zone:

```python
markets["zone"] = pd.cut(markets["lon"], bins=[20, 28, 33, 41],
                         labels=["West", "Centre", "East"])

print(markets[["market", "lon", "zone", "price"]].to_string(index=False))
print()
print(markets.groupby("zone", observed=True)["price"].mean().round(1))
```

```text
    market   lon   zone  price
      Kyiv 30.52 Centre     38
      Lviv 24.03   West     34
   Kharkiv 36.23   East     44
     Odesa 30.73 Centre     39
    Dnipro 35.05   East     42
Chernivtsi 25.94   West     33

zone
West      33.5
Centre    38.5
East      43.0
Name: price, dtype: float64
```

The chaos has turned into a staircase: the further east, the more expensive the bread. The prices did not change. What changed is the angle we look at them from: now one of the dimensions is **space**.

##### 🧬 The transformation

```mermaid
flowchart LR
    Table --> Coordinates --> Map --> Insight
```

##### 🧠 Conclusion

```text
A map is the decompression of spatial structure
```

Anna's Big Idea for Marta: *“Bread in the east is UAH 9–10 more expensive than in the west; packages with bread should go to Kharkiv and Dnipro first”*.

??? question "Check yourself"
    Why could you not see the regularity after sorting by price, but it appeared after grouping by zones?

    Sorting orders only by the price itself and does not know where a city is. Grouping by zone adds a new dimension (space), and along it you see a systematic difference between the zones.

---

#### 🗺️ 2. Mapping as a thinking tool

A map is not “a nice picture at the end of a report” but a **tool of analysis**. On it the brain sees in a second what would take minutes in a table: neighbours, crowding, empty places.

##### 🧬 Types of maps

| Type | What it shows | Example at the fund |
|---|---|---|
| 📊 **Choropleth** | intensity by region: a region is coloured by its value | average bread price by oblast |
| 📍 **Point map** | separate events or objects | markets, warehouses, package distribution points |
| 🔥 **Heatmap** (density) | density of events | where most requests for help come from |

##### 🧠 The model

```mermaid
flowchart TD
    Data --> Map --> VisualPattern --> Insight
```

Anna draws a point map following the SWD rules: all the markets are **grey** (context), and the one the story is about is **red**; the title states the conclusion at once, instead of “Bread prices by city”.

```python
import matplotlib.pyplot as plt

week = markets[["market", "lat", "lon"]].copy()
week["price"] = [38, 34, 44, 51, 42, 33]      # a new week: Odesa is UAH 51

colors = ["#d62728" if m == "Odesa" else "#b0b0b0" for m in week["market"]]

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.scatter(week["lon"], week["lat"], s=week["price"] * 8, c=colors)
for _, m in week.iterrows():
    ax.annotate(f'{m["market"]} UAH {m["price"]}', (m["lon"], m["lat"]),
                xytext=(8, 4), textcoords="offset points", fontsize=9)

ax.set_title("Bread in Odesa costs UAH 13 more than in neighbouring cities", loc="left")
ax.set_aspect(1 / 0.64)          # ≈ 1/cos(50°): so that Ukraine is not “stretched”
ax.axis("off")                    # Marta does not need axes with degrees
plt.show()
```

The chart has six circles where the cities are: the size of a circle shows the price, five circles are grey and one is red. The eyes go straight to Odesa (colour is a preattentive attribute), and the title explains why it matters. Where the number “UAH 13” comes from, we will see in point 4.

##### 📌 Why it works

- the brain sees space better than a table;
- a map compresses complexity: six rows × three columns become one picture.

??? question "Check yourself"
    You need to show **in which oblasts** the share of families asking for help is the largest. Which type of map will you choose?

    A choropleth: the value belongs to a whole oblast, so the oblast is coloured by intensity. A point map suits separate objects, and a heatmap suits the density of many events.

---

#### 🔥 3. Clusters (hotspots)

##### 📌 Definition

A cluster (hotspot) is a **local concentration**: a place where there are noticeably more events or high values than around it. A simple example: on a taxi map in the evening, the area of the railway station and the night clubs lights up, because orders crowd there.

##### 🧬 The architecture

```mermaid
flowchart LR
    Points --> Density --> Cluster
```

In the example from point 1, the “East” is a small cluster of expensive bread: two neighbouring markets, both more expensive than the rest. One expensive market is not yet a cluster. A cluster is formed by several neighbours that deviate in the same way.

##### 📉 Examples

- crime in a few city blocks;
- sales around a new shopping centre;
- flood zones along a river bed.

##### 🧠 Insight

```text
A cluster is a signal in space
```

---

#### 🚨 4. Spatial anomalies

##### 📌 Definition

A spatial anomaly is a **deviation from the neighbours**, not from the country's average. A price of UAH 51 in Kharkiv would be almost normal for the east, but in Odesa it “sticks out”.

!!! note "📖 Story"
    Taras brings the data for a new week: bread in Odesa is suddenly UAH 51. “Maybe it's my mistake?” he asks. Anna decides to compare Odesa not with the whole country but with the **nearest** cities.

To find neighbours you need the distance between points. A straight distance in degrees will not do here (see point 9 for why), so Anna calculates the distance over the Earth's surface with the haversine formula:

```python
import numpy as np

def haversine_km(lat1, lon1, lat2, lon2):
    """Distance over the Earth's surface (radius 6371 km)."""
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371 * np.arcsin(np.sqrt(a))

rows = []
for _, m in week.iterrows():
    dist = haversine_km(m["lat"], m["lon"], week["lat"], week["lon"])
    neighbours = week[(dist > 0) & (dist <= 450)]          # neighbours within 450 km
    rows.append({"market": m["market"],
                 "price": m["price"],
                 "neighbours": neighbours["price"].mean().round(1),
                 "difference": (m["price"] - neighbours["price"].mean()).round(1)})

local = pd.DataFrame(rows)
print(local.to_string(index=False))
print()
print("Country average:", round(week["price"].mean(), 1))
```

```text
    market  price  neighbours  difference
      Kyiv     38        42.5        -4.5
      Lviv     34        33.0         1.0
   Kharkiv     44        40.0         4.0
     Odesa     51        37.7        13.3
    Dnipro     42        44.3        -2.3
Chernivtsi     33        41.0        -8.0

Country average: 40.3
```

What we can see:

- Odesa is **UAH 13.3** more expensive than its neighbours, the biggest deviation in the table. Against the “country average” (40.3) the difference is smaller, and the anomaly is easy to miss.
- Kharkiv is also more expensive than its neighbours, but only by UAH 4: for the east this is normal.
- Is Chernivtsi “UAH 8 cheaper”? Its neighbour Odesa pushed up the neighbours' average. One anomaly distorts the estimate around it, so first check the suspicious point, and only then work out the rest.

##### 🧬 The model

```mermaid
flowchart TD
    NormalArea --> Compare --> AnomalyArea
```

##### 📉 Example

- a district with unusually high sales;
- a stretch of river with an abnormal water level compared with the gauging stations upstream and downstream.

##### 🧠 Conclusion

```text
An anomaly is a break in the spatial pattern
```

Next, Anna acts like a detective: an anomaly can be a mistake (Taras typed the price of Borodinsky bread instead of rye bread), or it can be a signal (a supply chain broke, delivery got more expensive). So she first calls the market, and only then takes a conclusion to Marta.

??? question "Check yourself"
    Why is comparing with neighbours better than comparing with the country average?

    A country is not uniform: in the east prices are systematically higher. The country average mixes different zones, and a local jump gets lost in it. Neighbours have similar conditions, so a deviation from them is a real spatial signal.

---

#### 🔗 5. Space as a driver of causality

Space affects behaviour, processes and results. A coordinate is not just “the address of a row” but **part of the cause**.

##### 🧬 The architecture

```mermaid
flowchart LR
    Location --> Environment --> Behavior --> Data
```

##### 📌 Examples

- near a university, cafés are busier in the evening;
- near a river, the flood risk is higher;
- near a highway there is more traffic and more road accidents;
- for “Bread Basket”: the closer to the front line, the longer and more expensive the logistics, and so the higher the prices in the east.

##### 🧠 Conclusion

```text
Location → a cause, not just a coordinate
```

But be careful: “it is more expensive in the east” is a **pattern**. That logistics is the cause is a **hypothesis** that still has to be checked (see 3.7 on correlation and causality).

---

#### 🌊 6. Space in hydrology

Hydrology is a classic example where space is the physics of the process itself: water flows where the terrain leads it.

##### 🧬 The model

```mermaid
flowchart TD
    Terrain --> Slope --> Runoff --> Flood
```

##### 📌 Factors

- **DEM** (digital elevation model): the height of each cell;
- **slope**: how steep the ground is;
- **land use**: asphalt, forest, arable land (how fast water soaks in);
- **distance to river**.

##### 📉 Example

Water builds up in a low place and runs off quickly from a steep slope (runoff). The fund is choosing where to rent a warehouse, and Anna filters out places with a flood risk by two spatial features:

```python
points = pd.DataFrame({
    "warehouse":       ["A", "B", "C", "D"],
    "height_above_river_m": [1.5, 12.0, 3.0, 25.0],
    "to_river_m":      [80, 900, 250, 2000],
})

points["flood_risk"] = (
    (points["height_above_river_m"] < 5) & (points["to_river_m"] < 500)
)
print(points.to_string(index=False))
```

```text
warehouse  height_above_river_m  to_river_m  flood_risk
        A                   1.5          80        True
        B                  12.0         900       False
        C                   3.0         250        True
        D                  25.0        2000       False
```

This is a simplified rule, not a hydrological model, but the logic is the same: **low + close = risk**.

##### 🧠 Insight

```text
Space determines how water moves
```

---

#### ⚙️ 7. Spatial operations (GIS logic)

GIS (geographic information systems) have a few basic operations that almost all spatial queries are built from:

| Operation | Question | Example at the fund |
|---|---|---|
| **distance** | how far? | how many km from the warehouse to a market |
| **buffer** | what is within a radius of N? | all markets within 300 km |
| **intersection** | what overlaps? | which distribution points fall into a flood zone |
| **spatial join** | which region does a point belong to? | assign each market to an oblast |

##### 📌 The model

```mermaid
flowchart LR
    Geometry --> Operation --> Result
```

##### 🧠 Example: “all objects within a radius”

The fund's warehouse is in Vinnytsia. Marta asks: “Where can a van get to and back in one day?” Anna reckons that this is up to 300 km one way:

```python
WAREHOUSE = (49.23, 28.47)   # the fund's warehouse in Vinnytsia
markets["km"] = haversine_km(WAREHOUSE[0], WAREHOUSE[1],
                             markets["lat"], markets["lon"]).round()

print(markets[["market", "km"]].sort_values("km").to_string(index=False))
print()
near = markets[markets["km"] <= 300]          # a 300 km “buffer”
print("Within 300 km:", list(near["market"]))
```

```text
    market    km
      Kyiv 200.0
Chernivtsi 213.0
      Lviv 327.0
     Odesa 349.0
    Dnipro 489.0
   Kharkiv 565.0

Within 300 km: ['Kyiv', 'Chernivtsi']
```

Two spatial stories meet here, and together they create the tension that a decision starts from: the most expensive bread (Kharkiv, Dnipro) is **the furthest** from the warehouse. The Big Idea for Marta: *“The east needs bread the most, but you cannot get there from Vinnytsia in a day. We should open a second warehouse in Dnipro”*. The distance here is a straight line (“as the crow flies”); the real route by road is longer, and for an exact plan you need a routing tool.

In practice, `geopandas` (`buffer`, `sjoin`, `distance`) and `shapely` are used for such operations. The logic is the same as in the code above, only with geometries instead of pairs of numbers.

??? question "Check yourself"
    Which operation answers the question “in which oblast is each distribution point”?

    A spatial join: each point gets the attributes of the polygon (oblast) it falls into.

---

#### 🤖 8. Spatial + ML (GeoAI)

Space can be not only a map but also a **feature for a model**: the distance to the warehouse, the height, the slope, the average price of the neighbours from point 4.

##### 🧬 The architecture

```mermaid
flowchart TD
    SpatialData --> Features --> Model --> Prediction
```

##### 📌 Examples

- flood prediction from a DEM, slope and rainfall;
- land classification from satellite images;
- DEM error modelling: where the elevation model is the most wrong.

##### 🧠 Insight

```text
Space → a feature for a model
```

The columns `km` and `neighbours` from the examples above are already ready-made spatial features. One day Anna will pass them to a model that forecasts next month's price.

---

#### ⚠️ 9. Typical mistakes

##### ❌ 1. Ignoring space

The data is analysed as an ordinary table (treating it as tabular), and a city becomes just a text label. That is why in point 1 the regularity “the east is more expensive” first looked like noise.

##### ❌ 2. MAUP (modifiable areal unit problem)

The conclusion depends on **how you cut the territory into zones**. Anna tries to split the same six markets in two ways:

```python
markets["west_east"] = pd.cut(markets["lon"], [20, 28, 33, 41],
                              labels=["West", "Centre", "East"])
markets["north_south"] = markets["lat"].map(
    lambda lat: "North" if lat >= 49 else "South")

print(markets.groupby("west_east", observed=True)["price"].mean().round(1))
print()
print(markets.groupby("north_south")["price"].mean().round(1))
```

```text
west_east
West      33.5
Centre    38.5
East      43.0
Name: price, dtype: float64

north_south
North    38.7
South    38.0
Name: price, dtype: float64
```

The same data gives two opposite conclusions: “a difference of UAH 10” and “almost no difference”. The scale and the borders of the zones (city, oblast, macro-region) change the result. So always ask yourself whether the zone borders make sense for your question.

##### ❌ 3. Ignoring spatial autocorrelation

Neighbouring points are similar to each other: if it is expensive in Dnipro, it is most likely expensive in Kharkiv too. So ten markets from one region are not ten independent pieces of evidence but more like one. In point 4 we also saw the other side: one anomaly “colours” the estimate of its neighbours (Chernivtsi).

##### ❌ 4. Wrong projection

Degrees are angles, not kilometres. Anna first calculated the Kyiv–Kharkiv distance “the school way”, with the Pythagorean theorem in degrees:

```python
dlat, dlon = 49.99 - 50.45, 36.23 - 30.52
naive_deg = np.hypot(dlat, dlon)
print(f"Distance in degrees: {naive_deg:.2f}°")
print(f"If 1° = 111 km:      {naive_deg * 111:.0f} km")

# A degree of longitude gets shorter north of the equator
for lat in [0, 46.5, 50.5]:
    print(f"1° of longitude at latitude {lat:>4}°: {111.32 * np.cos(np.radians(lat)):.0f} km")

print(f"Real Kyiv–Kharkiv distance: {haversine_km(50.45, 30.52, 49.99, 36.23):.0f} km")
```

```text
Distance in degrees: 5.73°
If 1° = 111 km:      636 km
1° of longitude at latitude    0°: 111 km
1° of longitude at latitude 46.5°: 77 km
1° of longitude at latitude 50.5°: 71 km
Real Kyiv–Kharkiv distance: 409 km
```

An error of more than 200 km! At the latitude of Ukraine a degree of longitude is about 1.5 times shorter than at the equator. That is why coordinates are stored in EPSG:4326 (degrees), while **distances, areas and buffers** are calculated either with the haversine formula or after reprojecting into a metric system (for example, UTM).

##### 🧠 Conclusion

```text
Space is easy to distort
```

??? question "Check yourself"
    A colleague says: “I made a buffer of 0.1 around each market”. What is wrong?

    The buffer is built in degrees (EPSG:4326), not in metres. 0.1° of latitude is about 11 km, but 0.1° of longitude at the latitude of Ukraine is only about 7 km, so the “circle” comes out as a squashed ellipse. First reproject the data into a metric system (UTM), then build the buffer in metres.

---

#### 🧠 10. How an analyst thinks

```mermaid
flowchart TD
    System --> Space --> Structure --> Pattern
```

##### 📌 The analyst's way

Not “where is the point”, but:

```text
How does space shape the system?
Where do clusters appear?
Why right here?
```

---

#### 🔥 Summary

The narrative arc of Anna's story went like this:

1. **Plot:** Marta asks where to take the bread.
2. **Rising action:** the price table looks like chaos until coordinates are added to it.
3. **Climax:** the east is more expensive, Odesa is an anomaly, and the greatest need is the furthest from the warehouse.
4. **Resolution:** check the price in Odesa and discuss a second warehouse in Dnipro.

```mermaid
flowchart LR
    Data --> Spatial --> Map --> Pattern --> Insight
```

How each pattern adds its own dimension:

| Pattern | What it gives |
|---|---|
| filtering | focus |
| aggregation | compression |
| grouping | structure |
| comparison | meaning |
| time | dynamics |
| **spatial** | **the geometry of the system** |

```text
Space turns data into the geometry of a system
```

---

### 🔗 3.7. Relationship Analysis

```text
Correlation ≠ causation
```

!!! note "📖 Story"
    Marta Petrivna is scrolling through the news: “The dollar has gone up again. Anna, tell me honestly: is bread getting more expensive *because of* the exchange rate? If so, we will buy flour in advance, before the hryvnia falls further.”
    Anna can already calculate means, filter, group and compare. But this is a question about **two variables at once**: is the movement of one linked to the movement of the other? And, most importantly, does one *cause* the other?

This pattern answers the question:

👉 *How is the movement of one variable linked to the movement of another?*

```mermaid
flowchart LR
    X --> Relationship --> Y
```

The previous patterns looked at one variable from different angles:

| Pattern | What it does |
|---|---|
| Aggregation | compresses one variable into a number |
| Grouping | shows its structure by categories |
| Comparison | finds a difference |
| **Relationship** | looks at how **two or more** variables move **together** |

This is where multidimensional thinking begins: analytics gets interesting where interaction appears.

---

#### 🔬 1. Correlation

**An everyday example.** Two friends are walking in a park. If they always walk in step, their steps are “correlated”. If one walks while the other stands, and the other way round, the correlation is negative. If each walks on their own, there is no correlation. Correlation measures exactly this **synchrony of movement** and says nothing about who leads whom.

Anna takes the 12 months of 2024: the average dollar rate and the average price of a loaf of rye bread.

```python
import pandas as pd

months = pd.date_range("2024-01-01", periods=12, freq="MS")
df = pd.DataFrame({
    "date": months,
    "usd_rate": [37.8, 38.0, 38.9, 39.4, 39.8, 40.6, 40.9, 41.2, 41.3, 41.2, 41.3, 41.9],
    "bread":    [31.5, 31.9, 32.0, 32.6, 33.1, 33.0, 33.8, 34.4, 34.3, 35.0, 35.6, 35.9],
})
r = df["usd_rate"].corr(df["bread"])
print(f"Correlation rate ↔ bread: {r:.2f}")
```

```text
Correlation rate ↔ bread: 0.93
```

The number 0.93 is very close to +1. Anna is already about to write to Marta “Yes, bread follows the rate”, but let's first stop at what this number means.

```text
corr(X, Y) ∈ [-1, +1]
```

| Value | What it means |
| -------- | ------------------------- |
| +1 | a perfect direct relationship: X grows → Y grows |
| ≈ 0 | there is no **linear** relationship |
| -1 | a perfect inverse one: X grows → Y falls |

Classic examples: temperature ↑ → ice cream sales ↑ (positive), rain ↑ → ice cream sales ↓ (negative).

By default, `Series.corr()` calculates the **Pearson coefficient**. For a whole table there is `DataFrame.corr()`, which gives an “each with each” matrix:

```python
import pandas as pd

# Prices in 6 cities for one month
prices = pd.DataFrame({
    "market": ["Kyiv", "Lviv", "Kharkiv", "Odesa", "Dnipro", "Chernivtsi"],
    "bread":  [42.0, 38.5, 36.0, 39.0, 37.5, 35.0],
    "milk":   [44.0, 41.0, 38.5, 42.0, 40.0, 37.0],
    "sugar":  [31.0, 34.0, 29.5, 27.0, 33.5, 30.0],
}).set_index("market")

print(prices.corr().round(2))
```

```text
       bread  milk  sugar
bread   1.00  0.99   0.07
milk    0.99  1.00   0.02
sugar   0.07  0.02   1.00
```

The diagonal is always 1 (a variable correlates with itself), and the matrix is symmetric. You can see that bread and milk are more expensive in the same cities, while sugar lives its own life. Such a matrix is usually drawn as a heatmap (in the “Seaborn + Plotly” notebook it is `sns.heatmap(df.corr(), annot=True)`). By SWD, it is better here to use **grey** cells for weak relationships and **one saturated colour** only for strong ones, so that the eye finds the main thing at once.

```mermaid
flowchart LR
    ScatterPlot --> Pattern --> Correlation
```

Before you calculate a number, look at a **scatter plot**: one number will show neither the shape of the relationship nor the outliers.

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots()
ax.scatter(df["usd_rate"], df["bread"], color="grey")
ax.set_xlabel("Rate, UAH per $")
ax.set_ylabel("Rye loaf, UAH")
ax.set_title("Bread and the dollar rose together during 2024")  # a title that states the conclusion
plt.show()
```

??? question "Check yourself"
    The correlation between X and Y is −0.9. Does it mean the relationship is “weak” because the number is negative?

    No. The sign shows the **direction** (X grows → Y falls), and the absolute value shows the **strength**. −0.9 means a relationship just as strong as +0.9, only inverse.

---

#### ⚠️ 2. Correlation ≠ causation (the most important rule)

```text
Correlation ≠ Causation
```

Two processes can move together and still not affect each other.

**A classic example.** In summer more sunglasses are sold, and in summer more people drown. The correlation is high. The conclusion “sunglasses cause drowning” is absurd. In fact both processes have a **common cause**: the heat.

```mermaid
flowchart TD
    Heat[Heat] --> Sunglasses[Sunglasses sales]
    Heat --> Swimming[Swimming]
    Swimming --> Drowning[Drowning]
```

!!! note "📖 Story"
    Anna remembers this example and asks herself: “What if my 0.93 is ‘sunglasses and drowning’ too? What do the rate and bread have in common, apart from a possible effect of one on the other?”
    The answer is simple: **time**. In 2024 almost everything got more expensive: salaries, fuel, rent. Both series simply grew together with the calendar.

Anna checks this hypothesis. She correlates each series with the month number, and then removes the common trend: instead of price levels she looks at **month-to-month changes** (`pct_change`).

```python
df["month_no"] = range(1, 13)   # just the “month number”: time itself
print("Bread ↔ month number:", round(df["bread"].corr(df["month_no"]), 2))
print("Rate ↔ month number:", round(df["usd_rate"].corr(df["month_no"]), 2))

# Remove the common trend: look at month-to-month changes, %
changes = df[["usd_rate", "bread"]].pct_change().dropna() * 100
print(changes.round(1).head(4))
print("Correlation of changes:", round(changes["usd_rate"].corr(changes["bread"]), 2))
```

```text
Bread ↔ month number: 0.99
Rate ↔ month number: 0.96
   usd_rate  bread
1       0.5    1.3
2       2.4    0.3
3       1.3    1.9
4       1.0    1.5
Correlation of changes: -0.48
```

This is the climax of the story. Bread correlates with the *calendar* (0.99) even more strongly than with the rate (0.93). Once the common trend is removed, the link between the monthly jumps of the rate and of bread disappears: −0.48 on 11 points is noise, not an “inverse relationship”. In the month when the rate jumped by 2.4%, bread went up by only 0.3%.

**The rule:** if two series both grow over time, the correlation of their **levels** will almost always be high. This is **spurious correlation**. Correlate **changes** (`pct_change()`, `diff()`), not levels.

!!! tip "The Big Idea for Marta"
    “In 2024 bread and the dollar rose in price together, but the months when the rate jumped did not match the months when bread jumped. There are no grounds to buy flour in advance *because of the rate*. It is better to watch how prices move on the markets themselves.”

**On real data.** The same effect is visible in the WFP prices (run from the root of the book's repository):

```python
import pandas as pd

wfp = pd.read_csv("data/wfp_food_prices_ukr.csv", parse_dates=["date"])
retail = wfp[(wfp["pricetype"] == "Retail") & (wfp["currency"] == "UAH")]

# Average price over all markets, by month: rows are months, columns are goods
goods = ["Bread (rye)", "Buckwheat grits", "Milk", "Sugar"]
monthly = (retail[retail["commodity"].isin(goods)]
           .pivot_table(index="date", columns="commodity", values="price", aggfunc="mean")
           .dropna())
print("Months:", len(monthly))
print("\nCorrelation of price levels:")
print(monthly.corr().round(2))
print("\nCorrelation of monthly changes (%):")
print(monthly.pct_change().corr().round(2))
```

```text
Months: 45

Correlation of price levels:
commodity        Bread (rye)  Buckwheat grits  Milk  Sugar
commodity                                                 
Bread (rye)             1.00             0.75  0.92   0.84
Buckwheat grits         0.75             1.00  0.61   0.78
Milk                    0.92             0.61  1.00   0.80
Sugar                   0.84             0.78  0.80   1.00

Correlation of monthly changes (%):
commodity        Bread (rye)  Buckwheat grits  Milk  Sugar
commodity                                                 
Bread (rye)             1.00             0.03  0.44   0.52
Buckwheat grits         0.03             1.00 -0.01   0.15
Milk                    0.44            -0.01  1.00   0.20
Sugar                   0.52             0.15  0.20   1.00
```

By levels, “everything is linked to everything” (0.61–0.92). By changes, only moderate links remain (bread ↔ sugar 0.52, bread ↔ milk 0.44), and buckwheat, it seems, moves on its own.

??? question "Check yourself"
    The number of cafés in a city and the number of road accidents have a correlation of 0.95. Should we close the cafés?

    No. Both values depend on the **size of the city**: where there are more people, there are more cafés and more cars. Compare “per 100,000 residents”, and the link will most likely disappear.

---

#### 🔍 3. Confounding variables (hidden factors)

A **confounder** is a third variable that affects both X and Y at the same time and creates a “false” link between them.

```mermaid
flowchart TD
    Z --> X
    Z --> Y
```

Examples: temperature → ice cream sales + sunglasses sales; the state of the economy → salaries + prices; time → the exchange rate + prices (as Anna has just seen).

!!! note "📖 Story"
    Taras brings a table and is delighted: “Look, where we have more distribution points, there are more requests! So the points attract people, we need to open more!”
    Anna suspects a third variable.

```python
import pandas as pd

cities = pd.DataFrame({
    "market":     ["Kyiv", "Kharkiv", "Odesa", "Dnipro", "Lviv", "Chernivtsi"],
    "population": [2950, 1420, 1010, 970, 720, 265],   # thousand residents
    "points":     [  59,   30,   19,   20,  14,    5],   # distribution points
    "requests":   [8850, 4400, 3100, 2800, 2200,  800],  # requests per month
}).set_index("market")
print("Points ↔ requests:", round(cities["points"].corr(cities["requests"]), 2))

# Divide by population to remove the common cause, “city size”
per_100k = cities[["points", "requests"]].div(cities["population"], axis=0) * 100
print(per_100k.round(1))
print("Per 100,000 residents:", round(per_100k["points"].corr(per_100k["requests"]), 2))
```

```text
Points ↔ requests: 1.0
            points  requests
market                      
Kyiv           2.0     300.0
Kharkiv        2.1     309.9
Odesa          1.9     306.9
Dnipro         2.1     288.7
Lviv           1.9     305.6
Chernivtsi     1.9     301.9
Per 100,000 residents: -0.2
```

The perfect correlation of 1.0 was simply “big cities are big in everything”. After normalizing by population the link disappeared: about 2 points and 300 requests per 100,000 residents everywhere.

**The rule:** an analyst always looks for a third variable. The usual suspects are **time**, **size** (population, sales volume) and **season**. You remove them by normalizing (per capita, in per cent), by switching to changes, or by comparing within groups (`groupby`).

??? question "Check yourself"
    Which two ways of removing a confounder have you already seen in this section?

    1) Correlating **changes** (`pct_change`) instead of levels, to remove a common trend over time. 2) **Normalizing** by the common cause (dividing by population).

---

#### 🔗 4. Types of relationships

Not every relationship is a straight line:

- **Linear:** X grows by 1 → Y grows by a constant amount.
- **Non-linear:** U-shaped (first grows, then falls), exponential (grows like an “avalanche”).
- **Monotonic:** grows all the time (or falls all the time), but not necessarily evenly.
- **No relationship:** a cloud of points without a shape.

**The catch.** The Pearson coefficient catches **only a linear** relationship. Anna looks at how many people come to a distribution point depending on the weather: in frost and heat people stay at home, and in mild weather they come.

```python
import pandas as pd

# How many people come to a distribution point depending on the temperature, °C
visits = pd.DataFrame({
    "temp":   [-15, -10, -5, 0, 5, 10, 15, 20, 25, 30, 35],
    "people": [ 40,  62, 78, 88, 95, 97, 94, 86, 75, 60, 41],
})
print("Pearson: ", round(visits["temp"].corr(visits["people"]), 2))
print("Spearman:", round(visits["temp"].corr(visits["people"], method="spearman"), 2))
```

```text
Pearson:  -0.02
Spearman: -0.05
```

The dependence is very strong (a U-shaped arc), yet both coefficients show “zero”. A correlation ≈ 0 does not mean “there is no relationship”. It means “there is no **linear** (or monotonic) relationship”. That is exactly why you draw a scatter plot first.

For **monotonic but non-linear** relationships there is the **Spearman correlation**. It compares not the values themselves but their ranks (1st, 2nd, 3rd place…):

```python
import pandas as pd

# The queue grows not linearly but like an “avalanche”: 1.5 times more people each day
days = pd.Series(range(1, 11), name="day")
queue = pd.Series([round(10 * 1.5 ** d) for d in range(10)], name="queue")
print(queue.tolist())
print("Pearson: ", round(days.corr(queue), 2))
print("Spearman:", round(days.corr(queue, method="spearman"), 2))
```

```text
[10, 15, 22, 34, 51, 76, 114, 171, 256, 384]
Pearson:  0.9
Spearman: 1.0
```

The queue grows **every day without exception**, so Spearman gives a perfect 1.0. Pearson gives 0.9, because the points lie not on a straight line but on a curve.

| Method | `method=` | Catches |
|---|---|---|
| Pearson | `"pearson"` (default) | a linear relationship; sensitive to outliers |
| Spearman | `"spearman"` | a monotonic relationship; robust to outliers |
| Kendall | `"kendall"` | monotonic; handy on small samples |

```text
Correlation ≠ only linearity
```

??? question "Check yourself"
    Pearson = 0.05. Anna writes to Marta: “Temperature and attendance are not linked”. What is wrong with this?

    Pearson sees only a linear relationship. Attendance may depend on temperature in a U shape, as in the example above. First you need to look at a scatter plot.

---

#### 🔬 5. Covariance vs correlation

**Covariance** shows the **direction** of joint movement (+ or −), but its size depends on the units of measurement. **Correlation** is **normalized covariance** (covariance is divided by the product of the standard deviations), so it always lies in [−1, +1] and does not depend on units.

```python
import pandas as pd

df = pd.DataFrame({
    "bread_uah": [31.5, 31.9, 32.0, 32.6, 33.1, 33.0],
    "milk_uah":  [38.0, 38.4, 38.3, 39.0, 39.6, 39.4],
})
df["bread_kop"] = df["bread_uah"] * 100   # the same price, but in kopiikas

print("cov(UAH, UAH): ", round(df["bread_uah"].cov(df["milk_uah"]), 3))
print("cov(kop, UAH): ", round(df["bread_kop"].cov(df["milk_uah"]), 3))
print("corr(UAH, UAH):", round(df["bread_uah"].corr(df["milk_uah"]), 3))
print("corr(kop, UAH):", round(df["bread_kop"].corr(df["milk_uah"]), 3))
```

```text
cov(UAH, UAH):  0.415
cov(kop, UAH):  41.5
corr(UAH, UAH): 0.992
corr(kop, UAH): 0.992
```

The prices are the same, only written in kopiikas (100 kopiikas = 1 hryvnia), yet the covariance grew 100 times. The correlation did not change. So to compare “how strong the link is” we use correlation, while covariance is used “under the hood” (in statistics, PCA, portfolio risk estimation).

---

#### 🧪 6. Causality

Causality is a different level: not “they move together” but “a change in X **causes** a change in Y”.

```mermaid
flowchart LR
    Cause --> Effect
```

A correlation from a table does not prove causality. It is proved by **control**:

- **an experiment:** you change X yourself and watch Y;
- **a control group:** some of the subjects get no changes;
- **randomization:** chance decides who goes into which group, so that the groups differ in nothing but X.

!!! note "📖 Story"
    Marta wants to know whether SMS reminders increase the number of people who collect their packages. Anna does not calculate the correlation “got an SMS ↔ came”, because more active people get SMS messages more often, and that is the same confounder.
    Instead she suggests an experiment: next month 300 randomly chosen recipients will get an SMS, and 300 others will not. The difference in turnout between the groups will be the estimate of the **causal** effect (this is an A/B test, see the Comparison pattern).

```text
Causality = control
```

---

#### 🔁 7. Relationships in systems

Separate links add up to the structure of a system: the exchange rate affects the price of fuel, fuel affects logistics, logistics affects the price of bread, and the price of bread affects the number of requests to the fund. A system is a **graph of dependencies**.

```mermaid
flowchart TD
    Variables --> Network --> System
```

```text
Without relationships there is no system
```

#### 🤖 8. Relationships in ML

Machine learning is the automatic learning of relationships between features and a target variable.

```mermaid
flowchart LR
    Features --> Model --> Prediction
```

An example from hydrology: water level = f(rain, terrain, soil). For the fund: the number of requests next month = f(prices, season, city). A model learns the same correlations, so it inherits all their traps: false trends, hidden factors, non-linearity.

```text
ML = learning relationships
```

---

#### ⚠️ 9. Typical mistakes

| Mistake | What it looks like | Cure |
|---|---|---|
| ❌ Mixing up correlation and causation | “The points attract people” | look for a third variable, run an experiment |
| ❌ Ignoring confounders | correlating the levels of series with a trend | `pct_change()`, normalization, comparison within groups |
| ❌ Overfitting relationships | finding a “regularity” on 6 points | more data, a check on new data |
| ❌ Ignoring non-linearity | Pearson ≈ 0 → “not linked” | scatter plot, `method="spearman"` |

```text
Relationships are easy to misread
```

---

#### 🧠 10. How an analyst thinks

```mermaid
flowchart TD
    Variables --> Relationships --> System --> Behavior
```

An analyst does not stop at “there is a correlation of 0.93”. They ask:

```text
What is the cause?
What is the effect?
What is the hidden factor?
```

#### 🚀 Summary

```mermaid
flowchart LR
    Data --> Relationship --> Structure --> Insight
```

Anna's story went through a full arc. First there was a **question** (“is bread getting more expensive because of the rate?”), then a **temptation** (a correlation of 0.93), then a **twist** (both series simply grow over time), and finally a **resolution**: watch the market, not the rate.

How all the patterns fit together:

| Pattern | Role |
|---|---|
| filtering | focus |
| aggregation | compression |
| grouping | structure |
| comparison | meaning |
| time | dynamics |
| spatial | geometry |
| **relationship** | **the logic of the system** |

```text
Relationships are the language a system speaks
```

### ⚖️ 3.8. Distribution Analysis

!!! note "📖 Story"
    Marta Petrivna flips through Anna's report: "The average bread price in Lviv is 39 hryvnias. In Kharkiv it is also 39. So it is the same there, can we plan the purchases the same way?"
    Anna opens the raw data and sees that in Lviv the price stayed flat for the whole half-year, while in Kharkiv it jumps from 29 to 49. The same average hides two completely different stories.

This section is about what lies **below** the average: spread (variance), outliers, skewness and the overall **shape of the distribution**.

```mermaid
flowchart LR
    Data --> Distribution --> Shape --> Insight
```

```text
Distribution = the anatomy of data
```

Aggregation (3.1) squeezes a thousand numbers into one. Distribution answers the question **whether you can trust that one number**.

---

#### 🔬 1. Why distribution is critical

**An everyday example.** Two students have an average grade of 8. All of Olia's grades are 7–9. Half of Maksym's grades are 12 and half are 4. The average is the same, but the conclusion is different: Olia is stable, and Maksym is either a genius or misses something. The average alone will not show it.

It is the same with the prices in Anna's story:

```python
import pandas as pd

prices = pd.DataFrame({
    "market": ["Lviv"] * 6 + ["Kharkiv"] * 6,
    "date": list(pd.date_range("2024-01-01", periods=6, freq="MS")) * 2,
    "price": [38, 39, 38, 40, 39, 40,      # Lviv: flat
              30, 48, 31, 47, 29, 49],     # Kharkiv: jumps
})
stats = prices.groupby("market")["price"].agg(["mean", "min", "max"])
print(stats)
```

```text
         mean  min  max
market                 
Kharkiv  39.0   29   49
Lviv     39.0   38   40
```

The `mean` column says "the same". The `min` and `max` columns say: in Kharkiv the price is spread over a range of 20 hryvnias, and in Lviv over only 2.

```text
An average without a distribution = an illusion
```

Without the distribution you see only the center, but not the variation or the structure.

??? question "Check yourself"
    Two markets have an average sugar price of 30 UAH. Which one extra number will you ask for to understand whether the markets are really alike?

    ??? success "Answer"
        A measure of spread: the standard deviation (`std`) or at least `min`/`max`. The same average does not mean the same behavior.

---

#### ⚖️ 2. Variance (variability)

Marta asks: "How much more unstable is Kharkiv, in numbers?" Anna needs one metric that measures the **spread around the average**.

```mermaid
flowchart LR
    Mean --> Spread --> Variance
```

Formally, variance is the average squared deviation from the mean:

```text
Var(X) = E[(X - μ)^2]
Std(X) = √Var(X)        ← in the same units as the data (UAH)
```

```python
spread = prices.groupby("market")["price"].agg(["mean", "var", "std"]).round(1)
print(spread)
spread["cv_%"] = (spread["std"] / spread["mean"] * 100).round(1)
print()
print(spread[["std", "cv_%"]])
```

```text
         mean   var  std
market                  
Kharkiv  39.0  98.0  9.9
Lviv     39.0   0.8  0.9

         std  cv_%
market            
Kharkiv  9.9  25.4
Lviv     0.9   2.3
```

How to read this:

* `var` is in "squared hryvnias", so it is hard to imagine. `std` is handier for people: "in Kharkiv the price usually differs from the average by about 10 UAH".
* `cv_%` (the coefficient of variation = `std / mean`) is the spread as a percentage of the average. With it you can compare products with different prices: buckwheat at 70 UAH and bread at 39.

Low variance means stability, high variance means uncertainty. In finance this is **volatility**, in hydrology it is the instability of a river flow, and in Anna's fund it is the risk that the purchase budget for Kharkiv "will not be enough".

```text
Variance = the level of uncertainty
High variance = the system is unstable
```

!!! tip "Big Idea for Marta"
    "The average bread price in Lviv and Kharkiv is the same, but in Kharkiv it swings by ±10 UAH every month. Let's put a 25% reserve for Kharkiv into the purchase budget."

??? question "Check yourself"
    To compare how stable the prices of oil (~70 UAH) and sugar (~30 UAH) are, why is `cv_%` better than `std`?

    ??? success "Answer"
        `std` depends on the scale: a more expensive product naturally has bigger deviations in hryvnias. `cv_%` divides the spread by the average, so it shows relative stability.

---

#### 🚨 3. Outliers

!!! note "📖 Story"
    Taras brings a table of bread prices collected by volunteers. Anna calculates the average: 1032 UAH per loaf. Marta Petrivna raises an eyebrow. Clearly, something is wrong in the table.

An **outlier** is a value that lies far from the main mass.

```mermaid
flowchart TD
    Data --> Normal
    Data --> Outlier
```

**An everyday example.** In your expense diary for a month: coffee 60, coffee 65, lunch 180… and 36,000: that is you paying for a laptop. It is not a mistake, but it is not a "typical expense" either. And "coffee 6500" looks like an extra zero.

A standard way to find outlier candidates is the **IQR rule** (interquartile range):

```python
raw = pd.DataFrame({
    "market": ["Kyiv", "Lviv", "Odesa", "Dnipro", "Chernivtsi",
               "Kharkiv", "Kyiv", "Odesa", "Lviv", "Dnipro"],
    "commodity": ["Rye bread"] * 10,
    "price": [42, 38, 40, 36, 35, 9999, 41, 0, 39, 58],
})
q1 = raw["price"].quantile(0.25)
q3 = raw["price"].quantile(0.75)
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
print(f"Q1 = {q1}, Q3 = {q3}, IQR = {iqr}")
print(f"'Normal' range: from {low} to {high} UAH")

outliers = raw[(raw["price"] < low) | (raw["price"] > high)]
print("\nSuspicious rows:")
print(outliers)
```

```text
Q1 = 36.5, Q3 = 41.75, IQR = 5.25
'Normal' range: from 28.625 to 49.625 UAH

Suspicious rows:
    market  commodity  price
5  Kharkiv  Rye bread   9999
7    Odesa  Rye bread      0
9   Dnipro  Rye bread     58
```

What happened: `Q1` and `Q3` are the borders of the "middle half" of the data. The rule marks as suspicious everything that is farther than 1.5 × IQR from these borders. Quantiles hardly react to 9999, so the limits stay sensible (unlike the mean).

Now the most important part: the rule **found candidates, not culprits**. Anna examines each row separately:

| Row | Value | What it is | Action |
|---|---|---|---|
| Kharkiv | 9999 | ❌ **Noise**: a "no data" placeholder in the volunteers' form | replace with `NaN` |
| Odesa | 0 | ❌ **Noise**: bread is never free, so this is a missing value | replace with `NaN` |
| Dnipro | 58 | 🔥 **Possibly a signal**: a volunteer wrote down the price in a shop near the railway station, where it really is higher | ask Taras again, keep it with a mark |

There are two kinds of outliers:

* **Noise**: a typing mistake, a bug, a sensor failure.
* **Signal**: fraud, a real anomaly, the start of a new pattern: a card transaction ×100, a sharp rise of the water level in a river, a price that shot up because of a blockade.

```text
An outlier = either a mistake or gold
Do not delete an outlier until you understand it
```

??? question "Check yourself"
    Why are the IQR limits calculated with quantiles and not with `mean ± 2·std`?

    ??? success "Answer"
        The outlier 9999 itself "inflates" both the mean and `std`, so limits based on them become very wide and the outlier hides itself. Quantiles (Q1, Q3) are robust to a few extreme values.

---

#### 📉 4. Skewness

!!! note "📖 Story"
    At the end of the month Marta asks: "Write in the report for the donors what our typical donation is." Anna calculates the average: more than 5000 UAH. "Great, we have generous donors!" Marta is delighted. Anna has doubts: she looked through the bank statement herself, and it is mostly hundreds of hryvnias.

**An everyday example.** In a company, 9 employees get 20 thousand UAH each, and the director gets 1 million. The "average salary" is 118 thousand. Not a single employee recognizes themselves in this number.

```python
donations = pd.Series(
    [100, 200, 150, 100, 300, 250, 200, 100, 150, 50_000],
    name="donation_uah",
)
print(f"Mean:     {donations.mean():>8.0f} UAH")
print(f"Median:   {donations.median():>8.0f} UAH")
print(f"Skewness (skew): {donations.skew():.2f}")
print(f"Donations smaller than the mean: {(donations < donations.mean()).sum()} of {len(donations)}")
```

```text
Mean:         5155 UAH
Median:        175 UAH
Skewness (skew): 3.16
Donations smaller than the mean: 9 of 10
```

9 out of 10 donations are smaller than the "average" one. One big donation from a company pulled the mean towards itself. The median (175 UAH) honestly answers the question "which donation is typical".

**Skewness** describes the shape of a distribution:

```mermaid
flowchart LR
    Symmetric --> SkewedLeft
    Symmetric --> SkewedRight
```

* **Symmetric** (`skew ≈ 0`): both tails are the same, as in a normal distribution. Mean ≈ median.
* **Right-skewed** (`skew > 0`): a long tail to the right: most values are small and a few are very large. Incomes, donations, real estate prices. Mean > median.
* **Left-skewed** (`skew < 0`): a tail to the left: most values are large and a few are very small. For example, grades on an easy exam. Mean < median.

Skewness often shows the **inequality of a system**: many small donors and a few big ones, many poor people and few very rich ones.

```text
The mean becomes useless with strong skew → use the median
Skewness decides which metric to use
```

!!! tip "A takeaway title for the donor report"
    Not "The average donation is 5155 UAH" but "The typical donation is 175 UAH: the fund stands on hundreds of people who care". It is both more truthful and a stronger story.

??? question "Check yourself"
    A table shows `mean = 40`, `median = 52`. Which way does the tail of the distribution "look"?

    ??? success "Answer"
        To the left (left-skewed, `skew < 0`): a few very small values pull the mean down, below the median.

---

#### 📏 5. Quantiles and `describe()`: a quick X-ray of a distribution

Before drawing charts, Anna always runs one line of code: `describe()`. It returns the "five numbers" of a distribution (minimum, Q1, median, Q3, maximum) plus the mean and `std`.

```python
prices = pd.Series([35, 36, 38, 38, 39, 40, 41, 42, 44, 58], name="price")
print(prices.describe().round(1))
print()
print(prices.quantile([0.1, 0.5, 0.9]))
```

```text
count    10.0
mean     41.1
std       6.5
min      35.0
25%      38.0
50%      39.5
75%      41.8
max      58.0
Name: price, dtype: float64

0.1    35.9
0.5    39.5
0.9    45.4
Name: price, dtype: float64
```

How to read it, like a detective:

* `mean` (41.1) > `50%` (39.5): a hint of a tail to the right.
* The jump from `75%` to `max`, 41.8 → 58, is much bigger than from `min` to `25%` (35 → 38). That is where the outlier sits.
* `quantile(0.9) = 45.4`: "90% of prices are not higher than 45 UAH". Marta will understand such a sentence without any statistics.

??? question "Check yourself"
    How can you find, in one line, the price below which 95% of the observations lie?

    ??? success "Answer"
        `prices.quantile(0.95)`.

---

#### 📊 6. Histogram and boxplot: see the shape

Numbers give hints, and a chart **shows** the shape. There are two main tools:

* A **histogram** splits the values into intervals and counts how many fall into each one. You can see humps, tails and gaps.
* A **boxplot** ("box and whiskers") draws the same five numbers: a box from Q1 to Q3, the median line, whiskers up to the 1.5 × IQR limits, and separate dots for outliers. It is handy for comparing several groups side by side.

You can "draw" a histogram with text even without a plotting library. Taras collected bread prices from several sources:

```python
bread = pd.Series([34, 35, 36, 35, 37, 34, 36,      # price per loaf
                   68, 70, 72, 69, 71],             # price per kg: a different unit!
                  name="price")
bins = pd.cut(bread, bins=[30, 40, 50, 60, 70, 80])
counts = bins.value_counts().sort_index()
for interval, n in counts.items():
    print(f"{str(interval):>9} | {'█' * n} {n}")
print(f"\nMean: {bread.mean():.1f} UAH, a price that no buyer paid")
```

```text
 (30, 40] | ███████ 7
 (40, 50] |  0
 (50, 60] |  0
 (60, 70] | ███ 3
 (70, 80] | ██ 2

Mean: 49.8 UAH, a price that no buyer paid
```

Two humps with a gap in the middle: a **bimodal (multimodal) distribution**. It almost always means that two different groups are mixed in one column. Here the reason is the units: some prices are per loaf and some are per kilogram. The mean of 49.8 landed exactly in the "valley", where there is not a single real value.

The same in matplotlib, with SWD principles: grey for context, one accent color for the main thing, and a takeaway title instead of "Histogram of prices":

```python
import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.5))

ax1.hist(bread, bins=range(30, 81, 5), color="lightgray", edgecolor="white")
ax1.axvline(bread.mean(), color="crimson", linewidth=2)
ax1.set_title("The mean (red line) falls into the 'valley' between two groups", loc="left")
ax1.set_xlabel("Price, UAH")

ax2.boxplot([prices], orientation="horizontal", widths=0.5)
ax2.set_title("One price (58 UAH) is far beyond the whiskers", loc="left")
ax2.set_yticks([])

for ax in (ax1, ax2):
    ax.spines[["top", "right"]].set_visible(False)   # remove the clutter
plt.tight_layout()
plt.show()
```

On the left chart the eye immediately sees the red line among the grey bars and understands that it is not where the data is. On the right one, a single dot beyond the whisker attracts attention without any labels.

Other shapes worth recognizing:

* **multimodal**: several humps → several subgroups (different markets, units, "before" and "after" periods);
* **heavy tails**: extreme values happen more often than they "should" (prices during a crisis);
* **clusters**: dense groups with gaps between them.

```mermaid
flowchart TD
    Distribution --> Shape --> Pattern --> Insight
```

```text
The shape of the distribution = the structure of the system
```

??? question "Check yourself"
    On a salary histogram you see two humps: around 15 and around 45 thousand UAH. What is your first hypothesis?

    ??? success "Answer"
        Two groups are mixed in the data (for example, part-time and full-time work, or two different regions or positions). Find the column that separates them and analyze the groups separately (3.3 Grouping).

---

#### 🌍 On real data: the price of rye bread by market

Do long tails happen in real data? Let's check the last month in the WFP file (run it from the root of the book's repository):

```python
df = pd.read_csv("data/wfp_food_prices_ukr.csv", parse_dates=["date"])
bread = df[(df["commodity"] == "Bread (rye)")
           & (df["unit"] == "KG")
           & (df["pricetype"] == "Retail")
           & (df["market"] != "National Average")]
last = bread[bread["date"] == bread["date"].max()]
print(f"Date: {last['date'].max():%Y-%m-%d}, markets: {len(last)}")
print(last["price"].describe().round(2))
print(f"skew: {last['price'].skew():.2f}")
top = last.nlargest(3, "price")[["market", "price"]]
print(top.to_string(index=False))
```

```text
Date: 2026-08-15, markets: 22
count    22.00
mean     57.94
std       8.52
min      46.51
25%      52.92
50%      55.54
75%      61.63
max      80.44
Name: price, dtype: float64
skew: 1.22
      market  price
  Chernivtsi  80.44
Zaporizhzhya  76.73
   Kyiv city  65.97
```

`skew = 1.22`, and the mean (57.94) is higher than the median (55.54): there is a tail to the right. It is created by a few markets where bread is noticeably more expensive. This is no longer a mistake but a **question for diagnostics** (level 1.2): why are Chernivtsi and Zaporizhzhia more expensive?

---

#### 🤖 7. Distribution in ML

Machine learning models also "feel" the shape of a distribution.

```mermaid
flowchart LR
    Data --> Distribution --> Feature --> Model
```

Many models (linear regression, k-NN, neural networks) work worse if a feature has a long tail or the features have different scales. So the data is prepared before training:

* **normalization / scaling**: bring the features to a common scale (for example, 0–1, or mean 0 and `std` 1);
* **transformation**: change the shape, most often a **log transform** for right skew.

```python
import numpy as np

donations = pd.Series([50, 100, 100, 150, 200, 200, 250, 300, 400, 500,
                       500, 700, 1000, 1500, 2000, 3000, 5000, 10000, 20000, 50000])
logged = np.log10(donations)
print(f"skew before: {donations.skew():.2f}")
print(f"skew after:  {logged.skew():.2f}")
print(f"mean / median before: {donations.mean():.0f} / {donations.median():.0f}")
print(f"mean / median after:  {logged.mean():.2f} / {logged.median():.2f}")
```

```text
skew before: 3.50
skew after:  0.73
mean / median before: 4798 / 500
mean / median after:  2.89 / 2.70
```

The logarithm "squeezes" large values more strongly than small ones: 50,000 and 50 become 4.7 and 1.7. The tail gets shorter, the skewness drops from 3.5 to 0.73, and the mean and median move closer together.

```text
ML depends on the shape of the distribution
```

??? question "Check yourself"
    Why can't you apply `np.log10` to a column that has prices equal to 0?

    ??? success "Answer"
        `log(0)` equals minus infinity. For such data people use `np.log1p(x)` (that is, `log(1 + x)`), or first find out whether 0 is a valid value at all (see outliers above).

---

#### ⚠️ 8. Typical mistakes

| ❌ Mistake | What it leads to | ✅ The right way |
|---|---|---|
| Looking only at the mean | "The average donation is 5155 UAH" misleads the donors | Compare the mean with the median, look at `describe()` |
| Ignoring variance | The same average, but the Kharkiv budget "is not enough" | Add `std` or `cv_%` next to the mean |
| Deleting outliers automatically | Together with 9999 you may throw away a real signal | Find candidates (IQR), then decide about each one |
| Ignoring skew | The tail drags the model and the report with it | Median for the report, log transform for the model |
| Not looking at the shape | Bimodality caused by different units goes unnoticed | A histogram before any conclusions |

```text
Distribution is the most often ignored part of analysis
```

---

#### 🧠 9. How an analyst thinks

```mermaid
flowchart TD
    Data --> Distribution --> Structure --> System
```

A beginner says: "I looked at the average." After this section, Anna asks herself four questions before every conclusion:

```text
What is the shape?        → histogram
What is the variation?    → std, cv_%
Are there outliers?       → IQR, boxplot
Is there skewness?        → mean vs median, skew()
```

Only after that does she write Marta one sentence with the conclusion.

---

#### 🔥 Summary

Anna's story ended with three decisions that a single average would not have given: a budget reserve for unstable Kharkiv, Taras's data cleaned of "9999" and "0", and an honest "typical donation" in the donor report.

Distribution completes the other patterns:

* filtering = focus
* aggregation = compression
* grouping = structure
* comparison = meaning
* time = dynamics
* spatial = geometry
* relationship = connections
* **distribution = anatomy**

```text
Distribution is a map of the inner structure of data
```

## 4. The full cycle of data analysis

!!! note "📖 Story"
    Monday morning. Marta Petrivna comes to Anna with a cup of coffee:
    "The fund's board meets on Friday. We have money for 300 extra food boxes. I need to know one thing: **where do we take them first?** People say bread has become much more expensive. Is it true? And where the most?"
    At the board meeting Anna will have three minutes. Not an hour, not a 20-slide presentation: three minutes.

Let's go through Anna's whole Friday task step by step. Each step of the cycle below is a separate part of her story.

```mermaid
flowchart TD
    Problem --> Data --> Cleaning --> Features --> Analysis --> Interpretation
    Interpretation --> Problem
```

1. Understanding the task
2. Looking over the data
3. Cleaning
4. Feature Engineering
5. Analysis
6. Interpretation

The arrow from the end back to the start is not decoration. A good analysis almost always ends with a **new question**.

---

### 4.1. Understanding the task: context first, code second

The most common beginner's mistake is to open a notebook and write `pd.read_csv` right away. Anna first takes a pen and paper and answers three questions:

| Question | Anna's answer |
|---|---|
| **Who is my audience?** | Marta Petrivna and the fund's board. Not analysts, little time. |
| **What decision are they making?** | Where to take the 300 boxes first. |
| **What do I need so that they can make it?** | Where bread is getting more expensive the fastest, and whether these numbers can be trusted. |

An everyday example: a doctor does not start with tests "just in case". First they ask what hurts. Tests come later, and only those that answer the question.

Another useful idea from the book *Storytelling with Data*: there are two different modes of work.

- **Exploratory**: you open a hundred oysters to find two pearls. Here you can build dozens of tables and charts, make mistakes, search.
- **Explanatory**: you show the audience **only the pearls**. Not all hundred oysters.

Marta does not want to see a hundred oysters. But Anna has to open them.

---

### 4.2. Looking over the data: the first meeting

Taras brought a table of rye bread prices from five cities for January and June. Anna looks at it before calculating anything:

```python
import pandas as pd

raw = pd.DataFrame({
    "date": ["2024-01-15", "2024-01-15", "2024-01-15", "2024-01-15", "2024-01-15",
             "2024-06-15", "2024-06-15", "2024-06-15", "2024-06-15", "2024-06-15",
             "2024-06-15", "2024-01-15"],
    "market": ["Kyiv", "Lviv", "Kharkiv", "Odesa", "Dnipro",
               "Kyiv", "Lviv", "Kharkiv", "Odesa", "Dnipro",
               "Kharkiv", "Kyiv"],
    "commodity": ["Rye bread"] * 12,
    "price": [34.0, 32.5, 31.0, 33.0, 30.5,
              36.0, 33.5, 39.5, 34.5, None,
              9999.0, 34.0],
})
print(raw.shape)
print(raw.head(3))
```

```text
(12, 4)
         date   market  commodity  price
0  2024-01-15     Kyiv  Rye bread   34.0
1  2024-01-15     Lviv  Rye bread   32.5
2  2024-01-15  Kharkiv  Rye bread   31.0
```

12 rows, but there are five cities and two months. There should be 10. Anna gets wary and looks deeper:

```python
print("Missing:", raw["price"].isna().sum())
print("Duplicates:", raw.duplicated().sum())
print(raw["price"].describe().round(1))
```

```text
Missing: 1
Duplicates: 1
count      11.0
mean      939.8
std      3004.6
min        30.5
25%        32.8
50%        34.0
75%        35.2
max      9999.0
Name: price, dtype: float64
```

**The average bread price is 940 hryvnias.** If Anna had taken this number to Marta, the meeting would have ended in laughter (or panic). But the median is 34 UAH, and the maximum is 9999. Someone typed "9999" instead of a price: a classic "placeholder" for when a person did not know the number.

The rule: before you calculate, **look at the data**: `shape`, `head`, `describe`, `isna`, `duplicated`. One `describe()` line is five seconds that save you from embarrassment.

---

### 4.3. Cleaning: every decision is a conscious one

```python
clean = (
    raw.drop_duplicates()                      # Kyiv entered twice
       .query("price < 1000")                  # 9999 is a typing mistake
       .dropna(subset=["price"])               # Dnipro has no price; query has already dropped it, but the intent is visible
       .assign(date=lambda d: pd.to_datetime(d["date"]))
)
print(len(raw), "→", len(clean), "rows")
print(clean["price"].describe().round(1))
```

```text
12 → 9 rows
count     9.0
mean     33.8
std       2.7
min      30.5
25%      32.5
50%      33.5
75%      34.5
max      39.5
Name: price, dtype: float64
```

Now the mean (33.8) and the median (33.5) almost match. That is a good sign: no big outliers are left.

Pay attention to Dnipro. We **did not replace** its June price **with zero**. Zero means "bread is free", but in fact it means "we do not know". The unknown must stay unknown (more about this in section 9).

---

### 4.4. Feature Engineering: creating a column that did not exist

The raw data has no answer to Marta's question. It has prices, but Marta cares about the **change** in prices. So Anna creates new features herself: the month and the percentage change.

```python
clean["month"] = clean["date"].dt.strftime("%Y-%m")
wide = clean.pivot_table(index="market", columns="month", values="price")
wide["change, %"] = (wide["2024-06"] / wide["2024-01"] - 1) * 100
print(wide.round(1).sort_values("change, %", ascending=False))
```

```text
month    2024-01  2024-06  change, %
market                              
Kharkiv     31.0     39.5       27.4
Kyiv        34.0     36.0        5.9
Odesa       33.0     34.5        4.5
Lviv        32.5     33.5        3.1
Dnipro      30.5      NaN        NaN
```

Feature engineering is the translation of a person's question into the language of columns. "Where did the price rise the most?" → the column `change, %`.

---

### 4.5. Analysis: what the numbers say

In Kharkiv bread became 27% more expensive in half a year, and in the other cities 3–6%. This is not "a bit more", it is **4–9 times faster**. Nothing can be said about Dnipro: there is no June price.

---

### 4.6. Interpretation: from a table to a story

Now comes the most important part. The table above is correct, but Marta does not need it. She needs a **decision**.

A **Big Idea** is one sentence that holds your position and what is at stake:

> Bread in Kharkiv became 27% more expensive in half a year, much faster than anywhere else, so the 300 new boxes should go there first, or Kharkiv families will feel the shortage the most.

**Three minutes at the board meeting.** Anna builds her talk along the classic narrative arc:

| Part of the arc | What Anna says |
|---|---|
| **Plot (context)** | "We have 300 boxes and a question: where first?" |
| **Rising tension** | "Bread is getting more expensive everywhere, by 3–6% on average. But one city stands out." |
| **Climax** | "In Kharkiv it is +27% in half a year." (one chart with Kharkiv highlighted in color) |
| **Resolution / call to action** | "I propose sending the first batch to Kharkiv. And I ask Taras to get the prices from Dnipro by Tuesday: we have a gap there." |

The **takeaway title** for the slide is not "Bread prices by city" but "Bread in Kharkiv is getting more expensive the fastest". Section 8 shows how to build such a chart.

Then the cycle closes: Marta asks "**Why** Kharkiv?", and a new round begins, now of diagnostic analytics.

??? question "Check yourself"
    Anna could have calculated `raw["price"].mean()` right away and taken the result to the board. Which step of the cycle would she have skipped, and what would have happened?

    ??? success "Answer"
        Looking over the data and cleaning it. She would have reported that bread costs 940 UAH on average, because of one value of 9999 and a duplicate.

---

## 5. How an analyst thinks

```mermaid
flowchart TD
    Question --> Hypothesis --> Test --> Insight
```

An analyst:

* asks questions
* tests hypotheses
* does not trust raw data

!!! note "📖 Story"
    At the board meeting a board member says with confidence: "But it is obvious: everything is more expensive in big cities. Let's take the boxes to Kyiv, Kharkiv and Odesa." Marta looks at Anna: "Is that so?"

An ordinary person would hear "obvious" and agree. An analyst hears a **hypothesis**: a statement that has to be tested. As in court: "obviously guilty" is not a verdict yet, you need evidence.

```python
import pandas as pd

june = pd.DataFrame({
    "market": ["Kyiv", "Lviv", "Kharkiv", "Odesa", "Dnipro", "Chernivtsi"],
    "population_k": [2950, 720, 1420, 1010, 970, 265],   # thousand residents
    "bread": [36.0, 33.5, 39.5, 34.5, 35.0, 33.0],
})
june["size"] = june["population_k"].map(lambda p: "big" if p >= 1000 else "smaller")
print(june.groupby("size")["bread"].agg(["mean", "count"]).round(1))
```

```text
         mean  count
size                
big      36.7      3
smaller  33.8      3
```

Here `big` means a city with a million people or more.

It seems the hypothesis is confirmed: bread is 3 UAH more expensive in big cities. But Anna does not stop at the average. She looks at the individual rows:

```python
print(june.sort_values("bread", ascending=False)[["market", "size", "bread"]])
```

```text
       market     size  bread
2     Kharkiv      big   39.5
0        Kyiv      big   36.0
4      Dnipro  smaller   35.0
3       Odesa      big   34.5
1        Lviv  smaller   33.5
5  Chernivtsi  smaller   33.0
```

It turns out that Kharkiv alone pulls the "big" average up. Odesa (a big city) is cheaper than Dnipro. And each group has only three cities: too few for a general conclusion.

Anna's answer at the meeting: "City size does not seem to be the main thing. The main thing is what is happening in Kharkiv specifically. I would not take boxes to Kyiv only because it is big."

The rule: **a group average is a hypothesis, not a conclusion.** Always look at who is inside the group and how many there are.

??? question "Check yourself"
    What are two reasons not to trust the line "big: 36.7, smaller: 33.8"?

    ??? success "Answer"
        1) The average is pulled by one outlier (Kharkiv). 2) The sample is tiny: three cities per group.

---

## 6. Typical mistakes (CRITICAL)

```mermaid
flowchart TD
    Errors --> Units
    Errors --> Aggregation
    Errors --> Correlation
    Errors --> Sample
    Errors --> Missing
```

* mixing units
* wrong aggregation
* correlation ≠ causation
* small sample bias
* missing data ignored

Anna ran into each of these mistakes during her first month at work. Here are five short stories.

---

### ❌ 6.1. Mixing units

!!! note "📖 Story"
    Anna calculated the average price of buckwheat: 46 UAH per kilogram. "It is getting cheaper!" she said happily. Taras looked over her shoulder: "But Odesa reports the price per 100 grams."

An everyday example: if you add heights in centimeters to heights in meters, the "average height" of a class comes out as 90, which is neither one thing nor the other.

```python
import pandas as pd

buckwheat = pd.DataFrame({
    "market": ["Kyiv", "Lviv", "Odesa"],
    "unit": ["KG", "KG", "100 G"],
    "price": [68.0, 64.0, 7.2],
})
print("Average price (naive):", round(buckwheat["price"].mean(), 1))
```

```text
Average price (naive): 46.4
```

That is the "naive" average price. The right way is to convert everything to one unit first:

```python
to_kg = {"KG": 1, "100 G": 10}          # how many "units" are in 1 kg
buckwheat["price_kg"] = buckwheat["price"] * buckwheat["unit"].map(to_kg)
print(buckwheat)
print("Average price per kg:", round(buckwheat["price_kg"].mean(), 1))
```

```text
  market   unit  price  price_kg
0   Kyiv     KG   68.0      68.0
1   Lviv     KG   64.0      64.0
2  Odesa  100 G    7.2      72.0
Average price per kg: 68.0
```

In fact Odesa is the most expensive. The rule: **before any aggregation, check the `unit` column** (`df["unit"].value_counts()`).

---

### ❌ 6.2. Wrong aggregation: "the average of averages"

!!! note "📖 Story"
    Marta asks: "How much does a family we help pay for bread on average?" Anna has the average prices for two regions. She takes the average of the two numbers.

An everyday example: in class A (30 students) the average grade is 10, in class B (2 students) it is 4. The "average grade of the school" is not 7, because 30 students weigh more than two.

```python
regions = pd.DataFrame({
    "region": ["Kyiv", "Chernivtsi"],
    "avg_price": [36.0, 33.0],      # average bread price, UAH
    "families": [900, 100],          # how many of the fund's families live in the region
})
print("Average of averages:", regions["avg_price"].mean())
weighted = (regions["avg_price"] * regions["families"]).sum() / regions["families"].sum()
print("Weighted average:  ", weighted)
```

```text
Average of averages: 34.5
Weighted average:   35.7
```

The rule: **an average of averages gives every group equal weight.** If the groups differ in size, calculate a weighted average (or aggregate from the raw rows).

---

### ❌ 6.3. Correlation ≠ causation

!!! note "📖 Story"
    Taras brought a "discovery": "The more volunteers we have, the more expensive bread is! The correlation is 0.99!"

```python
monthly = pd.DataFrame({
    "month": ["01", "02", "03", "04", "05", "06"],
    "bread": [33.0, 33.4, 34.1, 34.8, 35.5, 36.0],
    "volunteers": [40, 44, 47, 52, 55, 61],
})
print(round(monthly["bread"].corr(monthly["volunteers"]), 2))
```

```text
0.99
```

The number is correct, the conclusion is not. Volunteers do not raise the price of bread. Both series simply **grow over time**: the hidden common factor is time itself (and the war, which both brings people to the fund and drives inflation up). An everyday example: ice cream sales and the number of sunburns correlate, but ice cream does not burn you: summer causes both.

The rule: correlation says "these numbers move together", not "one causes the other". Look for a third factor and check on data without a common trend.

---

### ❌ 6.4. Small sample bias

!!! note "📖 Story"
    Anna made a "most expensive oil" ranking and put Chernivtsi in first place. Marta was already about to call the partners in Chernivtsi.

```python
oil = pd.DataFrame({
    "market": ["Kyiv", "Kyiv", "Kyiv", "Lviv", "Lviv", "Lviv", "Chernivtsi"],
    "price": [72.0, 74.0, 73.0, 70.0, 71.0, 69.0, 95.0],
})
print(oil.groupby("market")["price"].agg(["mean", "count"]).sort_values("mean", ascending=False))
```

```text
            mean  count
market                 
Chernivtsi  95.0      1
Kyiv        73.0      3
Lviv        70.0      3
```

The leader of the ranking, Chernivtsi, is **one** observation. Maybe it is a bottle of premium oil, or maybe a mistake. An everyday example: a restaurant with one "5 stars" rating is not better than a restaurant with a thousand "4.8" ratings.

The rule: **always show `count` next to `mean`.** Either mark the groups with very few observations or drop them.

---

### ❌ 6.5. Ignoring missing values

!!! note "📖 Story"
    To "remove the NaNs because they get in the way", Anna wrote `fillna(0)`. The average price of milk dropped almost by half.

```python
milk = pd.Series([40.0, 42.0, None, None, 41.0], name="milk",
                 index=["Kyiv", "Lviv", "Kharkiv", "Odesa", "Dnipro"])
print("mean():          ", milk.mean())
print("fillna(0).mean():", milk.fillna(0).mean())
print("Missing:", milk.isna().sum(), "of", len(milk))
```

```text
mean():           41.0
fillna(0).mean(): 24.6
Missing: 2 of 5
```

`mean()` in pandas skips NaN by itself, and that is correct. Zero means "milk is free". But there is a subtle point: even 41.0 is the average of only **three** cities out of five. If Kharkiv and Odesa sent no data exactly because there are problems there, the average will be too optimistic.

The rule: **count the missing values and say them out loud** ("data from 3 of 5 cities"). Do not fill with zeros what you do not know.

??? question "Check yourself"
    Match each mistake with one line of code that catches it: (a) mixed units, (b) a small sample, (c) missing values.

    ??? success "Answer"
        (a) `df["unit"].value_counts()`; (b) `.agg(["mean", "count"])`; (c) `df.isna().sum()`.

---

## 📊 7. Metrics and their meaning

!!! note "📖 Story"
    Taras is beaming: "Our report is a bomb! The views of the fund's posts tripled in three months!" Anna opens the same table and sees something else.

```python
import pandas as pd

report = pd.DataFrame({
    "month": ["April", "May", "June"],
    "post_views": [12_000, 25_000, 41_000],    # views of the fund's posts
    "requests": [500, 520, 610],               # requests from families
    "delivered_3d": [430, 400, 390],           # boxes delivered in ≤ 3 days
})
report["share_3d, %"] = (report["delivered_3d"] / report["requests"] * 100).round(1)
print(report)
```

```text
   month  post_views  requests  delivered_3d  share_3d, %
0  April       12000       500           430         86.0
1    May       25000       520           400         76.9
2   June       41000       610           390         63.9
```

The views are growing. But the share of families who got help on time is **falling**: from 86% to 64%. There are more requests, and not enough hands. One and the same table gives two opposite stories. Which one is true depends on **what we decided to measure**.

A metric is not just a number. It is:

```text
a standardized signal that describes the state of a system
```

### 🧠 The architecture of metrics

```mermaid
flowchart LR
    System --> Process --> Measurement --> Metric --> Decision
```

A metric is a bridge between what happens in the fund (the system) and what Marta decides:

```text
A metric = an interface between reality and a decision
```

### ⚠️ The fundamental rule

```text
What gets measured → gets optimized
```

This rule is also called Goodhart's law: when a measure becomes a target, it stops being a good measure. If you tell the volunteers "views are what matters", they will write more posts, not deliver more boxes.

So metrics:

* steer people's behavior
* steer systems
* shape decisions

```text
A bad metric = a bad system
```

---

### ⚠️ 7.1. The problem: vanity metrics

**Vanity metrics** are metrics that look good but mean nothing for a decision. Taras's views are a classic example. Others are:

* the number of likes
* the number of app downloads (and how many people actually use it?)
* the number of lines of code

A simple test: **"If this number doubles, what will we do differently?"** If the answer is "nothing", it is a vanity metric.

```text
Vanity metrics ≠ real value
A metric must lead to action
```

---

### 🧬 7.2. The architecture of a metric

```mermaid
flowchart TD
    RawData --> Processing --> Metric --> Dashboard --> Decision
```

The metric `share_3d, %` consists of four parts, and each of them can break:

1. **Data**: the table of requests and deliveries (and what if a courier forgot to mark a delivery?).
2. **Calculation logic**: `delivered_3d / requests` (do we count the requests that a family cancelled?).
3. **Visualization**: how to show it (a line by month).
4. **Interpretation**: what a drop means (not enough couriers? more requests?).

```text
A metric = the result of a pipeline
```

---

### 🎯 7.3. SMART: designing a good metric

```mermaid
flowchart LR
    S[Specific] --> M[Measurable] --> A[Achievable] --> R[Relevant] --> T[Time-bound]
```

Marta says: "I want the fund to work better." Anna turns this wish into a metric, letter by letter.

#### 🎯 S: Specific

A metric must be clear and unambiguous: two people must calculate it in the same way.

* ❌ "family satisfaction", "work better"
* ✅ "% of requests where the box was delivered within 3 days"
* ✅ "median time from request to delivery"

```text
A concept ≠ a metric
```

#### 📏 M: Measurable

A metric must be a number that you can get from data regularly. For this you need regular data collection, no duplicates, and validity (the delivery date cannot be earlier than the request date).

```text
Without data there is no metric
```

#### 🏆 A: Achievable

The target must be realistic. It comes from a **baseline** (where we are now) and a **benchmark** (where others are, or where we used to be):

```python
baseline = report["share_3d, %"].iloc[-1]
target = 85.0
print(f"Now: {baseline}%  →  target for September: {target}%  (gap {target - baseline:.1f} pp)")
```

```text
Now: 63.9%  →  target for September: 85.0%  (gap 21.1 pp)
```

85% is not taken out of thin air: in April the fund already had 86%. The same in business: churn = 25%, competitors (the benchmark) have 15% → the target is 15%. And "100% in a week" is not a target but a way to demotivate the team.

```text
A metric must have a real target
```

#### 🔗 R: Relevant

A metric must be connected to the goal. The fund's goal is for families to have food on time. Post views are hardly connected to it; the share of on-time deliveries is connected directly.

In IT the same anti-pattern is "the number of lines of code". Better: defects per 1000 lines (defects / 1000 LOC), response time.

```text
A metric must reflect value
```

#### ⏱️ T: Time-bound

"64% of deliveries on time": over what period? A day? A year? A metric without a time window has no meaning.

```mermaid
flowchart LR
    Data --> TimeWindow --> Metric
```

* fast processes → a day (requests during shelling)
* slow ones → a month / quarter (prices, the fund's budget)

A window that is too short is pure noise; one that is too long means you react too late.

```text
Time determines the quality of the signal
```

**The SMART summary for the fund:** "The share of requests delivered within 3 days, monthly; the target is 85% by September".

---

### 🔗 7.4. Metrics in a system

```mermaid
flowchart TD
    Metrics --> Monitoring --> Feedback --> SystemChange
```

Metrics create a **feedback loop**: Marta sees the drop to 64% → hires two more couriers → the share grows → next month's table will show it.

```text
Metrics steer the evolution of a system
```

---

### ⚙️ 7.5. Types of metrics

| Type | What it does | Example in the fund | Example in business |
|---|---|---|---|
| **Leading** | warn in advance | number of new requests | activity, engagement |
| **Lagging** | confirm after the fact | delivered boxes | profit, revenue |

In the table above, requests (`requests`) grow: 500 → 520 → 610. That is a **leading** signal: every new request will have to be fulfilled in the next few days. The share of deliveries on time is **lagging**: it falls when families have already not received their parcel. If Anna had looked at the requests every week and not in a monthly report, she would have warned Marta before the share fell.

```text
Leading → predict
Lagging → confirm
```

---

### ⚠️ 7.6. Typical mistakes with metrics

**❌ 1. The wrong metric.** Views instead of deliveries.

**❌ 2. Over-optimization.** The system "hacks" the metric. If couriers get a bonus for "delivered in ≤ 3 days", someone will start marking a delivery before arriving. The metric grows, reality does not.

**❌ 3. No context.** Is "64%" good or bad? Without a comparison (with April, with the target, with another fund) nobody knows.

**❌ 4. Ignoring the distribution: the average lies.**

```python
days = pd.Series([1, 2, 2, 2, 3, 3, 2, 1, 2, 30])   # days until delivery, 10 requests
print("Mean:", days.mean(), "days")
print("Median:", days.median(), "days")
print("Share ≤ 3 days:", (days <= 3).mean())
```

```text
Mean: 4.8 days
Median: 2.0 days
Share ≤ 3 days: 0.9
```

"4.8 days on average" sounds bad, but 9 out of 10 families got their box in 1–3 days. One request waited a month, and **it** is the one that deserves special attention (maybe it is a remote village?). The average hid both the good news and the bad news.

```text
Metrics are easy to distort
```

---

### 🧠 7.7. Analytical thinking

```mermaid
flowchart TD
    Reality --> Measurement --> Metric --> Decision --> Action --> Reality
```

An analyst does not think "I am calculating a metric" but:

```text
What does it optimize?
What behavior does it create?
Does it break the system?
```

??? question "Check yourself"
    Taras suggests a new metric: "the number of boxes handed out per month". What behavior can it create, and how can you improve it?

    ??? success "Answer"
        People can "pump up" the number by handing out boxes where it is easier to drive, not where the need is greatest. Better: the share of requests closed on time, ideally separately for each region.

### 🧾 Section summary

```mermaid
flowchart LR
    Data --> Metric --> Insight --> Decision --> System
```

If each analysis pattern has its own role:

* filtering = focus
* aggregation = compression
* grouping = structure
* comparison = meaning
* time = dynamics
* spatial = geometry
* relationship = connections
* distribution = shape

then metrics are what we use to **steer** a system:

```text
A metric is not a number, it is a mechanism for steering a system
```

---

## 🔥 8. Data → Insight

```mermaid
flowchart LR
    Data --> Graph --> Insight --> Action
```

!!! note "📖 Story"
    Thursday, the evening before the board meeting. Anna shows Marta her slide: five lines in different colors, a legend on the right, a grid, and the title "Bread prices by city, January–June 2024".
    Marta looks for about ten seconds and asks: **"And what am I supposed to do with this?"**

This moment is the heart of the section. The chart was correct. But it was not an **insight**.

### 🧠 The core idea

An insight is not a chart, it is:

```text
a decision that changes the system
```

```text
Insight = action
```

**What is NOT an insight:**

* a pretty chart
* statistics
* an average value
* correlation

**What is an insight** is the answer to the question:

```text
What are we going to do?
```

---

### 🧬 8.1. The full analytical pipeline

All the patterns from section 3 are steps towards one goal:

```mermaid
flowchart TD
    RawData --> Filtering
    Filtering --> Aggregation
    Aggregation --> Grouping
    Grouping --> Comparison
    Comparison --> Time
    Time --> Spatial
    Spatial --> Relationship
    Relationship --> Distribution
    Distribution --> Metrics
    Metrics --> Visualization
    Visualization --> Insight
    Insight --> Action
```

```text
The whole analysis exists for only one thing: action
```

---

### 📊 8.2. The role of charts (Graph ≠ Insight)

```mermaid
flowchart LR
    Data --> Visualization --> Interpretation --> Insight
```

A chart:

* shows a pattern
* highlights a problem
* reveals structure

But:

```text
A chart alone decides nothing
Visualization = an interface, not a result
```

An everyday example: a GPS shows a map, but you decide whether to go. A good GPS also **highlights the route**, it does not just draw all the roads of the city. That is exactly what Anna's slide was missing.

---

### 🎨 8.3. How to turn a chart into an insight: the principles of Storytelling with Data

Before the meeting Taras did bring the prices from Dnipro, so now all five cities are on the chart. Anna redoes the slide following the steps from Cole Nussbaumer Knaflic's book *Storytelling with Data*:

1. **Context.** The audience is Marta, the decision is where to take the boxes. So the chart must show **one city that stands out**.
2. **Choose an effective visual.** Change over time → a line chart. (Not a pie chart, not 3D.)
3. **Remove the clutter.** The grid, the frame, and the legend that makes the eyes jump back and forth all go. We put the labels right next to the lines.
4. **Focus attention.** Color is the strongest "preattentive" signal: the eye notices it before the brain starts reading. All cities are **grey** (that is context), and Kharkiv is **one bright color**.
5. **Think like a designer.** The title is not a description but a **conclusion** (a takeaway title).
6. **Tell a story.** The chart is the climax of the three-minute talk from section 4.6.

```python
import pandas as pd
import matplotlib.pyplot as plt

prices = pd.DataFrame({
    "Kyiv":   [34.0, 34.3, 34.8, 35.2, 35.6, 36.0],
    "Lviv":  [32.5, 32.6, 32.9, 33.1, 33.3, 33.5],
    "Kharkiv": [31.0, 32.4, 34.0, 35.9, 37.8, 39.5],
    "Odesa":  [33.0, 33.2, 33.6, 33.9, 34.2, 34.5],
    "Dnipro": [30.5, 31.4, 32.3, 33.2, 34.1, 35.0],
}, index=["Jan", "Feb", "Mar", "Apr", "May", "Jun"])

fig, ax = plt.subplots(figsize=(7, 4))
for market in prices.columns:
    is_focus = market == "Kharkiv"
    ax.plot(prices.index, prices[market],
            color="#d62728" if is_focus else "#bbbbbb",   # one accent, the rest is grey context
            linewidth=3 if is_focus else 1.5)
    ax.text(5.1, prices[market].iloc[-1], market, va="center",
            color="#d62728" if is_focus else "#888888")   # a label instead of a legend
ax.set_title("Bread in Kharkiv rose 27% in half a year, the fastest of five cities",
             loc="left", fontsize=11)
ax.set_ylabel("UAH per loaf")
ax.spines[["top", "right"]].set_visible(False)            # remove the extra frame
plt.show()
```

What Marta sees: four calm grey lines and one red line that goes steeply up. The title already states the conclusion, so the chart only **confirms** it. There is no legend to read: the label stands right next to the line. All of it takes two seconds.

Anna does not invent the numbers for the title, she calculates them:

```python
change = (prices.iloc[-1] / prices.iloc[0] - 1) * 100
print(change.round(1).sort_values(ascending=False))
```

```text
Kharkiv    27.4
Dnipro     14.8
Kyiv        5.9
Odesa       4.5
Lviv        3.1
dtype: float64
```

Compare the two titles:

| Descriptive (before) | Takeaway title (after) |
|---|---|
| "Bread prices by city, January–June 2024" | "Bread in Kharkiv rose 27% in half a year, the fastest of five cities" |
| The reader has to find what matters | The reader knows right away what matters and checks it on the chart |

??? question "Check yourself"
    Why are all the cities except Kharkiv grey? Wouldn't it be better to remove them altogether?

    ??? success "Answer"
        The grey lines are **context**: without them you cannot see that Kharkiv "stands out". Remove them, and there is nothing to compare "+27%" with. Grey lets you show them without distracting the reader.

---

### 🔍 8.4. What a real insight is

```text
Insight = Pattern + Interpretation + Decision
```

| | Example |
|---|---|
| ❌ not an insight | "Retention = 40%" · "The average bread price is 35 UAH" |
| ✅ insight | "Retention fell by 20% after the UI change → we need to bring back the old flow" |
| ✅ insight | "Bread in Kharkiv is getting more expensive the fastest of all cities → take the first batch of boxes there" |

Every real insight has an arrow "→" and a verb after it.

```text
An insight always comes with an action
```

---

### ⚙️ 8.5. Insight → Action → Feedback Loop

```mermaid
flowchart TD
    Insight --> Action
    Action --> System
    System --> Data
    Data --> NewInsight
```

Analytics is a cycle. The fund took boxes to Kharkiv → a month later Taras brings new data: are there fewer requests from there? The insight changed the system, and the system produced new data for the next insight.

```text
An insight changes the system → the system generates new data
```

---

### 🔬 8.6. Types of insights

The same four levels of analytics from section 1, using the bread story:

| Type | Question | In the fund |
|---|---|---|
| 📊 Descriptive | what happened | "Bread in Kharkiv is up 27%" |
| 🔍 Diagnostic | why | hypothesis: "Because flour delivery became more expensive" (it still has to be tested) |
| 🔮 Predictive | what will happen | "At this rate it will be ~43 UAH in August" |
| ⚖️ Prescriptive | what to do | "Take the first batch of boxes to Kharkiv" |

```text
A real insight = prescriptive
```

(Descriptive facts are a necessary foundation, but the fund's board meets for the sake of the last row.)

---

### ⚠️ 8.7. Anti-patterns (very important)

* ❌ **Data ≠ Insight**: 112 thousand WFP rows say nothing by themselves.
* ❌ **Dashboard ≠ Insight**: a dashboard with 30 charts, where everyone looks for their own thing, is a hundred oysters instead of two pearls.
* ❌ **Correlation ≠ Insight**: "volunteers correlate with prices" (section 6.3).
* ❌ **Over-analysis**: one more slice, one more table… and the board meeting was yesterday. Analysis without a decision.

```text
Without action, analysis = noise
```

---

### 🧠 8.8. Analytical thinking

```mermaid
flowchart TD
    Data --> Understanding --> Decision --> Action --> SystemChange
```

An analyst asks not "what does the data show?" but:

```text
What decision does this trigger?
How will it change the system?
```

---

### 🌊 8.9. Example: from rain to a flood warning

The same logic works far beyond the fund, for example in hydrology.

**Data:** water level ↑, rainfall ↑. On a chart you can see that both series have peaks. But a plain `corr()` gives a strange result: it is negative! Anna remembers the section on Time Analysis and checks the **delay** (lag):

```python
river = pd.DataFrame({
    "rain_mm": [0, 0, 25, 5, 0, 0, 0, 30, 2, 0, 0, 0],
    "level_cm": [120, 121, 120, 122, 150, 132, 124, 121, 123, 158, 135, 125],
})
for lag in range(4):
    r = river["rain_mm"].shift(lag).corr(river["level_cm"])
    print(f"rain {lag} days ago ↔ level today: r = {r:.2f}")
```

```text
rain 0 days ago ↔ level today: r = -0.36
rain 1 days ago ↔ level today: r = -0.18
rain 2 days ago ↔ level today: r = 0.96
rain 3 days ago ↔ level today: r = 0.02
```

**Insight:**

```text
After rain, the water level rises 2 days later
```

**Action:** a flood warning 48 hours ahead, so people have time to prepare.

```text
Insight → real impact
```

(Remember 6.3: 12 days is a small sample, and a high correlation does not yet prove a cause. Here the physics of the process supports it, but with real data you need a longer series.)

---

### 🧾 Section summary

```mermaid
flowchart LR
    Data --> Insight --> Action --> Impact
```

If:

* filtering = focus
* aggregation = compression
* grouping = structure
* comparison = meaning
* time = dynamics
* spatial = geometry
* relationship = connections
* distribution = shape
* metrics = steering

then:

```text
Insight = a transformation of the system

Data by itself changes nothing.
Only a decision changes things.
```

---

## 🧠 9. Mental models

```mermaid
flowchart TD
    System[Data as a system] --> Reality[Data as a reflection]
    Reality --> Unknown[What we do not know]
```

!!! note "📖 Story"
    After half a year of work, Anna noticed a strange thing. She already knows pandas well. But she made her best conclusions not thanks to a new function but thanks to the habit of asking three questions about every table: **Where did this data come from? What does it really show? What is missing from it?**

### 🧠 The core idea

To become a strong analyst, it is not enough:

* to know Python
* to know SQL
* to know statistics

You need:

```text
to think with the right models
```

```text
Mental models = an analyst's operating system
```

```mermaid
flowchart LR
    Data --> Thinking --> Structure --> Insight
```

Tools (pandas, SQL) are programs. Mental models are the operating system they run on.

---

### ⚙️ 9.1. Data as a system

Data does not appear by itself. It is:

```text
the output of a system
```

```mermaid
flowchart TD
    System --> Process --> Data
```

Remember "9999" from section 4. A system created this number: a volunteer at a market with a phone, a form where the "price" field is required, and a person who did not know the price but had to enter something. If you understand the system, you will understand which mistakes to expect in the data.

Examples:

* transactions → the result of customer behavior
* log files → the result of a system's work
* water level → the result of physical processes
* WFP prices → the result of how and where volunteers collect prices

---

### 🪞 9.2. Data as a reflection of reality

```text
Data ≠ reality
```

Data is:

```text
a simplified projection of the world
```

```mermaid
flowchart LR
    Reality --> Measurement --> Data
```

An everyday example: a photo is not a person. It is flat, taken at one moment, from one angle. You can learn a lot from a photo, but not everything.

Every dataset is:

* **incomplete**: prices from 5 cities, not from the whole region;
* **distorted**: the price in a supermarket ≠ the price a family pays at the market;
* **aggregated**: one "bread price" for a month hides the difference between days and kinds of bread.

More examples:

* clicks ≠ interest
* sales ≠ satisfaction
* water level ≠ the whole water system

```text
A model works only as well
as the data matches reality
```

⚠️ A critical mistake is **blind trust in data**.

```text
Data is a shadow of reality, not reality itself
```

---

### 🕳️ 9.3. What we do not know (Unknown)

The biggest risk is:

```text
to think that we know everything
```

```mermaid
flowchart TD
    Known --> Unknown --> Risk
```

**On real data.** Anna counts how many markets WFP has sugar prices from in different years (the file `data/wfp_food_prices_ukr.csv`):

```python
import pandas as pd

df = pd.read_csv("data/wfp_food_prices_ukr.csv", parse_dates=["date"])
sugar = df[(df["commodity"] == "Sugar") & (df["market"] != "National Average")]
markets = sugar.groupby(sugar["date"].dt.year)["market"].nunique()
print(markets.loc[[2014, 2015, 2021, 2022, 2023, 2025]])
```

```text
date
2014    27
2015    25
2021    25
2022    25
2023    23
2025    23
Name: market, dtype: int64
```

Which markets disappeared between 2021 and 2025?

```python
gone = set(sugar.loc[sugar["date"].dt.year == 2021, "market"]) - set(
    sugar.loc[sugar["date"].dt.year == 2025, "market"])
print(sorted(gone))
```

```text
['Donetsk', 'Luhansk']
```

The series for the occupied and front-line regions break off. If we calculate the "average sugar price in Ukraine" for 2021 and 2025, we will compare **different sets of markets**. Exactly the places where life is probably the hardest have quietly dropped out of the data. This is **survivor bias**: we see only those who "survived" in the sample.

Types of "unknown":

**🔹 Missing variables**: the data was not collected or the needed features are absent (we have no family incomes, only prices).

**🔹 Bias**: a wrong sample, survivor bias (as above).

**🔹 External factors**: weather, the economy, people's behavior (a poor harvest, the hryvnia exchange rate, panic buying).

An analyst always asks:

```text
What is MISSING here?
```

```text
A strong analyst thinks about the unknown more than about the known
```

??? question "Check yourself"
    The average sugar price for 2023 (23 markets) is lower than it could be if Donetsk and Luhansk had stayed in the data. Why may the conclusion "prices have stabilized" be wrong?

    ??? success "Answer"
        Because the makeup of the sample changed: exactly the markets where prices are probably the highest disappeared. You have to compare the same set of markets (only those present in both years) and say openly about the rest: "no data".

---

### 🔗 9.4. Bringing the three models together

```mermaid
flowchart TD
    System --> Data
    Data --> Reality
    Reality --> Unknown
    Unknown --> Insight
```

These three models work together:

* **the system** → generates data (a volunteer enters a price);
* **the data** → reflects reality (but only a part of it: 23 markets, not all);
* **reality** → is always incomplete (the most important thing may be exactly where there is no data).

```text
Analytics = navigating between the system, reality and the unknown
```

---

### 🔥 The main formula

```text
Analytics = thinking + structure + signal
```

**🧠 1. Thinking** is the basis of everything: questions, hypotheses, a critical mind (the "it is obvious" from section 5 is not proof).

**⚙️ 2. Structure** is the methods: filtering, grouping, comparison, time, spatial and the other patterns from section 3.

**📡 3. Signal** is the result: insight → decision → action ("the first batch goes to Kharkiv").

---

### 🔁 9.5. The full model of analytics

```mermaid
flowchart TD
    Reality --> Data
    Data --> Structure
    Structure --> Signal
    Signal --> Insight
    Insight --> Action
    Action --> Reality
```

!!! note "📖 The end of the story (and the start of the next one)"
    On Friday Anna spoke for two minutes and forty seconds. The board voted for Kharkiv. A month later Taras brought a new table, and it already had a price from Dnipro. The cycle started again.

### 🔥 FINAL CONCLUSION

```text
Real analytics is not code.
It is the ability to see the signal through the noise,
the structure through the chaos,
and reality through the data.
```

