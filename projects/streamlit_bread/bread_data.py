"""Дані для дашборда «Хліб по областях»: чисті функції без Streamlit.

Тут немає жодного `st.*`, тому кожну функцію можна перевірити звичайним pytest,
а Streamlit-файли лише викликають їх і показують результат.
"""

from pathlib import Path

import pandas as pd

PRICES_FILE = "wfp_food_prices_ukr.csv"

# Регіональні ринки WFP з повними роками — з 2019-го (2018 має лише грудень).
FIRST_DATE = "2019-01-01"

# Товари, які фонд кладе в набір. Ключ — назва у файлі WFP, значення — підпис для людей.
COMMODITY_UA = {
    "Bread (first grade flour)": "Хліб із борошна першого ґатунку",
    "Bread (high grade flour)": "Хліб із борошна вищого ґатунку",
    "Bread (rye)": "Хліб житній",
    "Wheat flour": "Борошно пшеничне",
    "Buckwheat": "Гречка",
    "Potatoes": "Картопля",
    "Oil (sunflower)": "Олія соняшникова",
    "Sugar": "Цукор",
}

UNIT_UA = {"KG": "кг", "L": "л"}

OBLAST_UA = {
    "Avtonomna Respublika Krym": "АР Крим",
    "Cherkaska": "Черкаська",
    "Chernihivska": "Чернігівська",
    "Chernivetska": "Чернівецька",
    "Dnipropetrovska": "Дніпропетровська",
    "Donetska": "Донецька",
    "Ivano-Frankivska": "Івано-Франківська",
    "Kharkivska": "Харківська",
    "Khersonska": "Херсонська",
    "Khmelnytska": "Хмельницька",
    "Kirovohradska": "Кіровоградська",
    "Kyiv": "Київ",
    "Luhanska": "Луганська",
    "Lvivska": "Львівська",
    "Mykolaivska": "Миколаївська",
    "Odeska": "Одеська",
    "Poltavska": "Полтавська",
    "Rivnenska": "Рівненська",
    "Sevastopol": "Севастополь",
    "Sumska": "Сумська",
    "Ternopilska": "Тернопільська",
    "Vinnytska": "Вінницька",
    "Volynska": "Волинська",
    "Zakarpatska": "Закарпатська",
    "Zaporizka": "Запорізька",
    "Zhytomyrska": "Житомирська",
}


def find_data_dir(start: Path | None = None) -> Path:
    """Іде вгору від цього файлу, доки не знайде папку data/ з цінами WFP."""
    here = (start or Path(__file__)).resolve()
    for folder in [here, *here.parents]:
        candidate = folder / "data"
        if (candidate / PRICES_FILE).exists():
            return candidate
    raise FileNotFoundError(
        f"Не знайшов data/{PRICES_FILE} вище за {here}. "
        "Запускай застосунок із клону репозиторію книги."
    )


def read_prices(data_dir: Path | None = None) -> pd.DataFrame:
    """Читає ціни WFP і лишає регіональні ринки з 2019 року (без National Average)."""
    path = (data_dir or find_data_dir()) / PRICES_FILE
    raw = pd.read_csv(
        path,
        usecols=["date", "admin1", "market", "commodity", "unit", "price"],
        parse_dates=["date"],
    )
    prices = raw[
        raw["admin1"].notna()
        & raw["commodity"].isin(list(COMMODITY_UA))
        & (raw["date"] >= FIRST_DATE)
    ].copy()
    prices["oblast"] = prices["admin1"].map(OBLAST_UA).fillna(prices["admin1"])
    prices["year"] = prices["date"].dt.year
    return prices.drop(columns="admin1").reset_index(drop=True)


def unit_of(prices: pd.DataFrame, commodity: str) -> str:
    """Одиниця, у якій продають товар: «кг» або «л»."""
    unit = prices.loc[prices["commodity"] == commodity, "unit"].iloc[0]
    return UNIT_UA.get(unit, unit)


def filter_prices(
    prices: pd.DataFrame,
    commodity: str,
    oblasts: list[str],
    years: tuple[int, int],
) -> pd.DataFrame:
    """Рядки одного товару за роки years; порожній список областей = усі області."""
    mask = (prices["commodity"] == commodity) & prices["year"].between(*years)
    if oblasts:
        mask &= prices["oblast"].isin(oblasts)
    return prices[mask]


def monthly_by_oblast(filtered: pd.DataFrame) -> pd.DataFrame:
    """Середня ціна за місяць у кожній області (у Києві два ринки — беремо середнє)."""
    return filtered.groupby(["oblast", "date"], as_index=False)["price"].mean()


def monthly_mean(filtered: pd.DataFrame) -> pd.DataFrame:
    """Середня ціна за місяць по всіх обраних областях."""
    return filtered.groupby("date", as_index=False)["price"].mean()


def change_by_oblast(filtered: pd.DataFrame, years: tuple[int, int]) -> pd.DataFrame:
    """Середня ціна за перший і останній рік періоду та зміна у %, від найбільшої.

    Область, де немає даних за один із двох років, випадає з порівняння.
    """
    first, last = years
    empty = pd.DataFrame(columns=["oblast", "price_first", "price_last", "change_pct"])
    if first >= last:
        return empty  # один рік — порівнювати нема з чим
    yearly = filtered.pivot_table(
        index="oblast", columns="year", values="price", aggfunc="mean"
    )
    if first not in yearly.columns or last not in yearly.columns:
        return empty
    table = (
        yearly[[first, last]]
        .dropna()
        .set_axis(["price_first", "price_last"], axis=1)
        .assign(change_pct=lambda d: (d["price_last"] / d["price_first"] - 1) * 100)
        .sort_values("change_pct", ascending=False)
        .reset_index()
    )
    return table


def missing_oblasts(filtered: pd.DataFrame, table: pd.DataFrame) -> list[str]:
    """Області, які є у вибірці, але випали з порівняння через пропуски."""
    return sorted(set(filtered["oblast"]) - set(table["oblast"]))


def kpis(table: pd.DataFrame) -> dict:
    """Числа для рядка KPI з таблиці change_by_oblast.

    Рахуємо лише області, де є обидва роки: інакше середня «стрибне»,
    коли з вибірки зникне дорога чи дешева область, хоча ціни не змінились.
    """
    if table.empty:
        return {"price_first": None, "price_last": None, "change_pct": None,
                "leader": None, "leader_pct": None, "oblasts": 0}
    price_first = table["price_first"].mean()
    price_last = table["price_last"].mean()
    return {
        "price_first": price_first,
        "price_last": price_last,
        "change_pct": (price_last / price_first - 1) * 100,
        "leader": table["oblast"].iloc[0],
        "leader_pct": table["change_pct"].iloc[0],
        "oblasts": len(table),
    }


def num(value: float, digits: int = 1, sign: bool = False) -> str:
    """Число по-українськи: кома замість крапки (45.08 → «45,08», зі sign — «+45,08»)."""
    text = f"{value:+.{digits}f}" if sign else f"{value:.{digits}f}"
    return text.replace(".", ",")


def csv_name(commodity: str, years: tuple[int, int]) -> str:
    """Ім'я файлу для завантаження: «Bread (rye)», (2021, 2025) → bread_rye_2021_2025.csv."""
    slug = "".join(ch if ch.isalnum() else "_" for ch in commodity.lower())
    return f"{'_'.join(filter(None, slug.split('_')))}_{years[0]}_{years[1]}.csv"
