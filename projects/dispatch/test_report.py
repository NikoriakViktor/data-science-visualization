from itertools import product

from report import DATES, MODES, PLACES, TIMES, report, view


def test_replay():
    morning = report(DATES[0], "10:00", "all", "known")
    corrected = report(DATES[0], "10:00", "all", "revised")
    later = report(DATES[0], "11:00", "all", "known")
    assert [r.parcels for r in (morning, corrected, later)] == [8, 16, 24]
    assert morning.calls == ("R2", "R3", "R4")
    assert corrected.included == ("R1", "R2", "R3")
    assert corrected.snapshot == "11:00" and corrected.calls is None
    assert later.calls == ()


def test_school_and_missing_day():
    assert report(DATES[0], "10:00", "school", "known").parcels == 0
    assert report(DATES[0], "10:00", "school", "revised").parcels == 4
    assert report(DATES[0], "10:03", "school", "known").calls == ("R4",)
    assert report(DATES[1], "10:00", "school", "known") is None


def test_filters():
    for time, mode in product(TIMES, MODES):
        total, mill, school = [report(DATES[0], time, place, mode) for place in PLACES]
        assert total.parcels == mill.parcels + school.parcels
        assert set(total.included) == set(mill.included + school.included)
    for args in product(DATES, TIMES, PLACES, MODES):
        for language in ("UK", "EN"):
            title, metrics, note = view(language, *args)
            assert args[0] in title and args[1] in title and note
            assert (metrics is None) == (args[0] == DATES[1])



def test_dash_filter_changes():
    from dash_app import app, render, translate

    assert app.server.test_client().get("/").status_code == 200
    assert translate("EN")[-2][2] == {"label": "School", "value": "school"}
    title, cards, message = render("EN", DATES[0], "10:03", "school", "known")
    assert "School" in title.children and "10:03" in title.children
    assert cards.children[0].children[1].children == "4"
    assert message.children == "Call about R4"
    assert not render("EN", DATES[1], "10:03", "school", "known")[1].children


def test_streamlit_filter_changes():
    from pathlib import Path
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(Path(__file__).with_name("streamlit_app.py"))).run()
    assert not app.exception
    assert app.metric[0].value == "8"
    app.selectbox(key="place").set_value("school").run()
    assert app.metric[0].value == "0"
    app.selectbox(key="time").set_value("10:03").run()
    assert app.metric[0].value == "4"
    assert app.info[0].value.endswith("R4")
    app.selectbox(key="date").set_value(DATES[1]).run()
    assert not app.exception and app.warning and not app.metric
