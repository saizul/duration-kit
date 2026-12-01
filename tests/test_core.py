from datetime import timedelta

import pytest

from duration_kit import DurationError, format_duration, parse, parse_timedelta


@pytest.mark.parametrize(
    "text,secs",
    [
        ("1h30m", 5400),
        ("90s", 90),
        ("1.5h", 5400),
        ("250ms", 0.25),
        ("1w", 604800),
        ("2d4h", 187200),
        ("2 days 3 hours", 183600),
        ("1 hour and 5 minutes", 3900),
        ("90 seconds", 90),
        ("1h, 2m, 3s", 3723),
        ("  15 MIN ", 900),
        (".5s", 0.5),
        ("PT1H30M", 5400),
        ("P1DT2H", 93600),
        ("PT0.5S", 0.5),
        ("P2W", 1209600),
        ("pt15m", 900),
        ("PT1,5S", 1.5),
        ("01:30:00", 5400),
        ("1:30", 90),
        ("1:02:03.5", 3723.5),
        ("+5m", 300),
    ],
)
def test_parse(text, secs):
    assert parse(text) == pytest.approx(secs)


@pytest.mark.parametrize(
    "text",
    [
        "",
        "abc",
        "5",
        "1y",
        "2 months",
        "1h1h",
        "5 parsecs",
        "1h x",
        "P",
        "PT",
        "P1Y",
        "P1M",
        "PT1H2",
        "1:75",
        "1:61:00",
        "h1",
        "--5m",
        "1mo",
    ],
)
def test_parse_errors(text):
    with pytest.raises(DurationError):
        parse(text)


def test_default_unit():
    assert parse("30", default_unit="s") == 30
    assert parse("2", default_unit="h") == 7200
    with pytest.raises(DurationError):
        parse("2", default_unit="fortnight")


def test_numbers_and_timedelta_input():
    assert parse(12) == 12.0
    assert parse(timedelta(minutes=2)) == 120
    with pytest.raises(DurationError):
        parse(True)
    with pytest.raises(DurationError):
        parse(float("inf"))


def test_negative():
    with pytest.raises(DurationError):
        parse("-5m")
    assert parse("-5m", allow_negative=True) == -300


def test_bounds():
    assert parse("5m", min="1m", max="10m") == 300
    with pytest.raises(DurationError, match="maximum"):
        parse("10m", max="5m")
    with pytest.raises(DurationError, match="minimum"):
        parse("10s", min=30)


def test_parse_timedelta():
    assert parse_timedelta("PT15M") == timedelta(minutes=15)


@pytest.mark.parametrize(
    "secs,style,out",
    [
        (5400, "compact", "1h30m"),
        (5400, "verbose", "1 hour 30 minutes"),
        (5400, "iso", "PT1H30M"),
        (5400, "clock", "01:30:00"),
        (0, "compact", "0s"),
        (0, "verbose", "0 seconds"),
        (0, "iso", "PT0S"),
        (90061, "compact", "1d1h1m1s"),
        (93600, "iso", "P1DT2H"),
        (172800, "iso", "P2D"),
        (1.5, "compact", "1.5s"),
        (60, "verbose", "1 minute"),
        (-90, "compact", "-1m30s"),
        (3723.5, "clock", "01:02:03.5"),
        (90000, "clock", "25:00:00"),
    ],
)
def test_format(secs, style, out):
    assert format_duration(secs, style=style) == out


def test_format_largest_unit():
    assert format_duration(1209600, largest="w") == "2w"
    assert format_duration(7200, largest="m") == "120m"
    with pytest.raises(ValueError):
        format_duration(1, largest="y")
    with pytest.raises(ValueError):
        format_duration(1, style="roman")


def test_format_timedelta():
    assert format_duration(timedelta(hours=2)) == "2h"


@pytest.mark.parametrize("text", ["1h30m", "2d4h5s", "PT1H2M3S", "45s", "1w2d"])
def test_round_trip(text):
    secs = parse(text)
    assert parse(format_duration(secs)) == secs
    assert parse(format_duration(secs, style="iso")) == secs
    assert parse(format_duration(secs, style="verbose")) == secs


@pytest.mark.parametrize("text", ["250us", "250\u00b5s", "250 microseconds"])
def test_microseconds(text):
    assert parse(text) == pytest.approx(0.00025)


def test_format_sub_millisecond():
    assert format_duration(0.00025) == "0.00025s"
    assert parse(format_duration(1.000250)) == pytest.approx(1.00025)
