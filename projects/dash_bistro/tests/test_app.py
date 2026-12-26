"""Callback — звичайна функція: викликаємо напряму, без браузера й сервера."""
import base64
import importlib
from pathlib import Path

import pytest
from dash._callback_context import context_value
from dash._utils import AttributeDict

import app
from uploads import parse_upload

STEPS = sorted(p.stem for p in Path(__file__).resolve().parents[1].glob("step_*.py"))
DAYS = ["Thur", "Fri", "Sat", "Sun"]
CSV = "total_bill,tip,sex,smoker,day,time,size\n40,4,Female,No,Sat,Dinner,2\n"


def upload(text: str) -> str:
    return "data:text/csv;base64," + base64.b64encode(text.encode()).decode()


@pytest.mark.parametrize("name", STEPS)
def test_every_step_builds_its_page(name):
    assert importlib.import_module(name).app.layout is not None


def test_saturday_is_the_best_day():
    fig = app.update_by_day(None, DAYS, "revenue", None)
    assert (fig.data[0].x[0], fig.data[0].y[0]) == ("Субота", 1778.4)


def test_click_changes_only_the_day():
    fig = app.update_bills(None, DAYS, "Fri")
    assert fig.layout.title.text == "П'ятниця, чеків: 19"


@pytest.mark.parametrize("source, expected", [("by-day.clickData", "Sat"), ("reset.n_clicks", None), ("days.value", None)])
def test_who_changed_the_day(source, expected):
    context_value.set(AttributeDict(triggered_inputs=[{"prop_id": source}]))
    assert app.choose_day({"points": [{"customdata": "Sat"}]}, 1, DAYS, None) == expected


def test_own_file_replaces_the_demo():
    rows, message = app.accept_file(upload(CSV), "saturday.csv")
    assert message == "saturday.csv, чеків: 1"
    assert app.update_kpis(rows, DAYS)[0].children[1].children == "$40"


@pytest.mark.parametrize("text, reason", [
    ("a,b\n1,2\n", "бракує стовпців"),
    (CSV.replace("40", "сорок"), "рядок 2"),
    (CSV.replace("40", "0"), "більшими за нуль"),
    (CSV.split("\n")[0] + "\n", "жодного чека"),
])
def test_bad_file_is_explained(text, reason):
    with pytest.raises(ValueError, match=reason):
        parse_upload(upload(text))


def test_no_days_is_not_a_crash():
    assert app.update_kpis(None, [])[3].children[1].children == "0"
    assert len(app.update_by_day(None, None, "orders", None).data[0].x or ()) == 0


def test_report():
    report = app.download_report(1, None, ["Sat"])
    assert report["content"].splitlines()[1] == "Субота,1778.4,260.4,87,20.44"
