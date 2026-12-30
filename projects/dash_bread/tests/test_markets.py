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
        "Kyiv — 67,53 грн/кг", "Kyiv city — 66,83 грн/кг"}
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
