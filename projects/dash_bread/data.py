"""Шар даних дашборду: знайти data/, прочитати CSV один раз і віддати готові таблиці.

Тут немає жодного імпорту з dash: ці функції можна викликати з ноутбука, з тестів
і з callbacks однаково.
"""
from functools import lru_cache
from pathlib import Path

import pandas as pd

PRICES_FILE = "wfp_food_prices_ukr.csv"
RATES_FILE = "exchange-rates_ukr.csv"

# Українські назви для меню. Значення в даних лишаються англійськими (як у ноутбуках).
NAMES_UA = {
    "Apples": "Яблука",
    "Barley": "Ячмінна крупа",
    "Beetroots": "Буряк",
    "Bread (first grade flour)": "Хліб (борошно 1 ґатунку)",
    "Bread (high grade flour)": "Хліб (борошно вищого ґатунку)",
    "Bread (rye)": "Хліб житній",
    "Bread (wheat)": "Хліб пшеничний",
    "Buckwheat": "Гречка",
    "Buckwheat grits": "Гречана крупа",
    "Butter": "Масло вершкове",
    "Cabbage": "Капуста",
    "Carrots": "Морква",
    "Curd": "Сир кисломолочний",
    "Eggs": "Яйця",
    "Fat (salo)": "Сало",
    "Fish (frozen)": "Риба заморожена",
    "Meat (beef)": "Яловичина",
    "Meat (chicken, fillet)": "Куряче філе",
    "Meat (chicken, whole)": "Курка ціла",
    "Meat (mixed, sausage)": "Ковбаса",
    "Meat (pork)": "Свинина",
    "Milk": "Молоко",
    "Millet": "Пшоно",
    "Oil (sunflower)": "Олія соняшникова",
    "Onions": "Цибуля",
    "Pasta": "Макарони",
    "Potatoes": "Картопля",
    "Rice": "Рис",
    "Semolina": "Манна крупа",
    "Sour cream": "Сметана",
    "Sugar": "Цукор",
    "Wheat flour": "Борошно пшеничне",
    "Wheat flour (first grade)": "Борошно пшеничне 1 ґатунку",
}
UNITS_UA = {"KG": "кг", "L": "л", "500 G": "500 г", "200 G": "200 г", "10 pcs": "10 шт"}

DEFAULT_COMMODITY = "Bread (first grade flour)"
DEFAULT_UNIT = "KG"


def find_data_dir(start: Path | None = None) -> Path:
    """Іде вгору від цього файлу, доки не знайде теку data/ з цінами WFP."""
    here = (start or Path(__file__)).resolve()
    for folder in [here, *here.parents]:
        candidate = folder / "data"
        if (candidate / PRICES_FILE).exists():
            return candidate
    raise FileNotFoundError(
        f"Не знайдено data/{PRICES_FILE} ні поруч із {here}, ні вище. "
        "Запускай застосунок із клону репозиторію книги."
    )


@lru_cache(maxsize=1)
def load_prices() -> pd.DataFrame:
    """Ціни WFP: лише регіональні ринки (без National Average) і лише їжа."""
    df = pd.read_csv(
        find_data_dir() / PRICES_FILE,
        usecols=["date", "admin1", "market", "latitude", "longitude", "category", "commodity", "unit", "price"],
        parse_dates=["date"],
    )
    df = df[df["admin1"].notna() & (df["category"] != "non-food")]
    return df.reset_index(drop=True)


@lru_cache(maxsize=1)
def load_rates() -> pd.DataFrame:
    """Курс UAH/USD по місяцях (серія FAO «Local currency units per USD»)."""
    rates = pd.read_csv(
        find_data_dir() / RATES_FILE,
        usecols=["StartDate", "Element", "Months", "Value"],
        parse_dates=["StartDate"],
    )
    # у файлі дві серії FAO і рядки «Annual value» з тією самою StartDate, що й січень
    rates = rates[(rates["Element"] == "Local currency units per USD")
                  & (rates["Months"] != "Annual value")]
    return rates.rename(columns={"StartDate": "date", "Value": "uah_per_usd"})[["date", "uah_per_usd"]]


def label(commodity: str) -> str:
    return NAMES_UA.get(commodity, commodity)


def unit_label(unit: str) -> str:
    return UNITS_UA.get(unit, unit)


def commodity_options() -> list[dict]:
    """Варіанти для dcc.Dropdown: українська назва на екрані, англійська — у value."""
    names = sorted(load_prices()["commodity"].unique(), key=label)
    return [{"label": label(name), "value": name} for name in names]


def units_for(commodity: str) -> list[str]:
    """Одиниці, в яких є ціни цього товару (у молока й сметани їх дві)."""
    df = load_prices()
    return sorted(df.loc[df["commodity"] == commodity, "unit"].unique())


def year_bounds() -> tuple[int, int]:
    dates = load_prices()["date"]
    return int(dates.dt.year.min()), int(dates.dt.year.max())


def select_prices(commodity: str, unit: str, years: list[int] | None = None) -> pd.DataFrame:
    """Ціни одного товару в одній одиниці по всіх ринках: date, market, price."""
    df = load_prices()
    mask = (df["commodity"] == commodity) & (df["unit"] == unit)
    if years:
        mask &= df["date"].dt.year.between(years[0], years[1])
    return df.loc[mask, ["date", "market", "price"]].sort_values(["date", "market"])


def median_by_month(prices: pd.DataFrame) -> pd.DataFrame:
    """Медіана по ринках на кожну дату: стійка до одного «дивного» ринку."""
    return prices.groupby("date", as_index=False)["price"].median()


def latest_by_market(prices: pd.DataFrame) -> pd.DataFrame:
    """Ціни на останню дату, від найдешевшого ринку до найдорожчого."""
    last = prices["date"].max()
    return prices[prices["date"] == last].sort_values("price")


def kpis(prices: pd.DataFrame) -> dict:
    """Чотири числа для карток: остання медіана, зміна за рік, найдорожчий ринок, к-сть ринків."""
    if prices.empty:
        return {}
    median = median_by_month(prices).set_index("date")["price"]
    last_date = median.index.max()
    year_ago = last_date - pd.DateOffset(years=1)
    change = None
    if year_ago in median.index:
        change = (median[last_date] / median[year_ago] - 1) * 100
    latest = latest_by_market(prices)
    top = latest.iloc[-1]
    return {
        "date": last_date,
        "median": float(median[last_date]),
        "change_pct": None if change is None else float(change),
        "top_market": top["market"],
        "top_price": float(top["price"]),
        "markets": int(latest["market"].nunique()),
    }


def price_vs_rate(commodity: str, unit: str) -> pd.DataFrame:
    """Медіанна ціна й курс на спільні місяці, обидва як індекс: перший місяць = 100."""
    median = median_by_month(select_prices(commodity, unit))
    median["month"] = median["date"].dt.to_period("M")
    rates = load_rates().assign(month=lambda d: d["date"].dt.to_period("M"))
    both = median.merge(rates[["month", "uah_per_usd"]], on="month", how="inner")
    if both.empty:
        return both
    both["ціна"] = both["price"] / both["price"].iloc[0] * 100
    both["курс"] = both["uah_per_usd"] / both["uah_per_usd"].iloc[0] * 100
    return both
