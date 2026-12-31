import pandas as pd

import app
import data
from pages import markets

BREAD = dict(commodity=data.DEFAULT_COMMODITY, unit="KG", years=[2014, 2026])


def test_dates_and_coincident_markets():
    options, day = markets.available_dates(BREAD)
    assert options[0]["value"] == day == "2026-08-15"
    points, title, note, table = markets.show_markets(day, BREAD)
    assert "08.2026" in title and "55,82" in note
    assert len(points) == 21 and len(table.children[1].children) == 22
    kyiv = next(p for p in points if p.center == [50.45, 30.52])
    assert kyiv.fillColor == markets.SHARED
    assert {d.children for d in kyiv.children[1].children.children} == {
        "Kyiv — 67,53 грн/кг (Δ 0,00 грн/кг)", "Kyiv city — 66,83 грн/кг (Δ +1,44 грн/кг)"}
    assert all(44 <= p.center[0] <= 53 and 22 <= p.center[1] <= 41 for p in points)


def test_no_stale_prices():
    empty = dict(BREAD, years=[2030, 2031])
    assert markets.available_dates(empty) == ([], None)
    for day in (None, "2026-08-15"):
        markers, _, note, table = markets.show_markets(day, empty)
        assert not markers and not table and "Немає" in note


def test_new_product_and_older_month():
    milk = dict(commodity="Milk", unit="L", years=[2016, 2017])
    options, day = markets.available_dates(milk)
    assert day.startswith("2017") and len(options) > 1
    _, title, _, _ = markets.show_markets(options[-1]["value"], milk)
    assert "Молоко" in title and "грн/л" in title and options[-1]["label"] in title


def test_map_page_and_dependencies():
    client = app.server.test_client()
    assert client.get("/map").status_code == 200
    assert client.get("/_dash-layout").status_code == 200
    deps = client.get("/_dash-dependencies").get_json()
    assert any("market-points.children" in d["output"] for d in deps)


def test_border_includes_crimea():
    polygons = markets.BORDER["geometry"]["coordinates"]
    assert any(33 < lon < 35 and lat < 44.6 for lon, lat in polygons[0][0])


def test_previous_calendar_month_only():
    rows = pd.DataFrame({
        "market": ["A", "B", "A", "B", "C"],
        "date": pd.to_datetime(["2025-12-15", "2025-11-15"] + ["2026-01-15"] * 3),
        "price": [51, 50, 50, 50, 50],
    })
    jan = markets.with_changes(rows, "2026-01-15")
    assert list(map(markets.delta, jan.change)) == ["-1,00", "—", "—"]
    assert "change" not in rows.columns
    assert markets.with_changes(rows.iloc[2:], "2026-01-15").change.isna().all()


def test_table_changes_follow_month():
    def changes(day):
        table = markets.show_markets(day, BREAD)[3]
        return {r.children[0].children: r.children[2].children
                for r in table.children[1].children}

    august = changes("2026-08-15")
    assert august["Kyiv"] == "0,00"
    assert august["Kyiv city"] == "+1,44"
    assert changes("2026-07-15")["Kyiv city"] != "+1,44"


def test_market_key_and_january_exercise():
    prices = data.load_prices()
    monthly = prices.assign(month=prices.date.dt.to_period("M"))
    assert not monthly.duplicated(["commodity", "unit", "market", "month"]).any()
    for start, expected in [(2026, 0), (2025, 21)]:
        rows = markets.selected_rows(dict(BREAD, years=[start, 2026]))
        january = markets.with_changes(rows, "2026-01-15")
        assert len(january) == 21 and january.change.count() == expected
