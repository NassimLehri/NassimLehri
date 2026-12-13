import pandas as pd
import plotly.graph_objects as go
import pytest

from services.charts import flag_partial_period, is_partial_period
from services.flow import period_start

NOW = pd.Timestamp("2026-10-07")


@pytest.mark.parametrize(
    "freq,end,expected",
    [
        ("ME", "2026-10-31", "2026-10-01"),
        ("QE", "2026-12-31", "2026-10-01"),
        ("YE", "2026-12-31", "2026-01-01"),
        ("W", "2026-10-11", "2026-10-05"),   # semaine finissant dimanche -> lundi
        ("2QE", "2026-12-31", "2026-07-01"),
    ],
)
def test_period_label_is_period_start(freq, end, expected):
    assert period_start(pd.Timestamp(end), freq) == pd.Timestamp(expected)


def test_daily_is_untouched():
    assert period_start(pd.Timestamp("2026-10-07"), "D") == pd.Timestamp("2026-10-07")


def test_partial_period_detection():
    assert is_partial_period("2026-10-01", "ME", NOW)
    assert not is_partial_period("2026-09-01", "ME", NOW)
    assert is_partial_period("2026-07-01", "2QE", NOW)


def test_flag_partial_period_marks_last_bar_and_point():
    bar = go.Figure(go.Bar(x=pd.to_datetime(["2026-08-01", "2026-09-01", "2026-10-01"]), y=[1, 2, 3]))
    assert flag_partial_period(bar, "ME", NOW)
    assert list(bar.data[0].marker.pattern.shape) == ["", "", "/"]
    line = go.Figure(go.Scatter(x=pd.to_datetime(["2026-07-01", "2026-10-01"]), y=[1, 2], mode="lines+markers"))
    assert flag_partial_period(line, "QE", NOW)
    assert line.data[0].marker.symbol[-1] == "circle-open"
