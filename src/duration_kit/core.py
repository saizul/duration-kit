"""Duration parsing and formatting."""

from __future__ import annotations

import math
import re
from collections.abc import Callable
from datetime import timedelta

UNITS: dict[str, float] = {
    "us": 0.000001,
    "\u00b5s": 0.000001,
    "microsecond": 0.000001,
    "microseconds": 0.000001,
    "ms": 0.001,
    "msec": 0.001,
    "millisecond": 0.001,
    "milliseconds": 0.001,
    "s": 1,
    "sec": 1,
    "secs": 1,
    "second": 1,
    "seconds": 1,
    "m": 60,
    "min": 60,
    "mins": 60,
    "minute": 60,
    "minutes": 60,
    "h": 3600,
    "hr": 3600,
    "hrs": 3600,
    "hour": 3600,
    "hours": 3600,
    "d": 86400,
    "day": 86400,
    "days": 86400,
    "w": 604800,
    "wk": 604800,
    "week": 604800,
    "weeks": 604800,
}
AMBIGUOUS = {"y", "yr", "year", "years", "mo", "month", "months"}
PART_RE = re.compile(r"(\d+(?:\.\d+)?|\.\d+)\s*([a-zA-Z\u00b5]+)")
ISO_RE = re.compile(
    r"^P(?!$)(?:(?P<w>\d+(?:[.,]\d+)?)W)?(?:(?P<d>\d+(?:[.,]\d+)?)D)?"
    r"(?:T(?=\d)(?:(?P<h>\d+(?:[.,]\d+)?)H)?(?:(?P<m>\d+(?:[.,]\d+)?)M)?(?:(?P<s>\d+(?:[.,]\d+)?)S)?)?$"
)
CLOCK_RE = re.compile(r"^(?:(\d+):)?(\d{1,2}):(\d{2}(?:\.\d+)?)$")


class DurationError(ValueError):
    """Raised for text that is not a valid duration."""


def _iso(text: str) -> float:
    if re.match(r"^P.*(\d+Y|\d+M.*T|^P\d+M$)", text) and "T" not in text.split("M")[0]:
        raise DurationError(f"{text!r}: ISO years and months are ambiguous; use days")
    m = ISO_RE.match(text)
    if not m:
        raise DurationError(f"{text!r} is not an ISO 8601 duration")
    mult = {"w": 604800, "d": 86400, "h": 3600, "m": 60, "s": 1}
    return sum(float(v.replace(",", ".")) * mult[k] for k, v in m.groupdict().items() if v)


def _clock(m: re.Match[str]) -> float:
    h, mnt, sec = m.groups()
    if h is not None and int(mnt) >= 60:
        raise DurationError("minutes must be below 60 in h:mm:ss")
    if float(sec) >= 60:
        raise DurationError("seconds must be below 60 in a clock duration")
    return int(h or 0) * 3600 + int(mnt) * 60 + float(sec)


def _parse_seconds(text: str, default_unit: str | None) -> float:
    raw = text.strip()
    if not raw:
        raise DurationError("empty duration")
    neg = raw.startswith("-")
    body = raw.lstrip("+-").strip()
    if body.upper().startswith("P"):
        value = _iso(body.upper())
    elif (cm := CLOCK_RE.match(body)) is not None:
        value = _clock(cm)
    elif re.fullmatch(r"\d+(?:\.\d+)?", body):
        if default_unit is None:
            raise DurationError(f"{text!r} has no unit (pass default_unit)")
        if default_unit not in UNITS:
            raise DurationError(f"unknown default unit {default_unit!r}")
        value = float(body) * UNITS[default_unit]
    else:
        cleaned = re.sub(r"\band\b|,", " ", body.lower())
        pos, value, used = 0, 0.0, set()
        for pm in PART_RE.finditer(cleaned):
            if cleaned[pos : pm.start()].strip():
                raise DurationError(
                    f"cannot parse {cleaned[pos : pm.start()].strip()!r} in {text!r}"
                )
            num, unit = pm.groups()
            if unit in AMBIGUOUS:
                raise DurationError(f"{unit!r} is ambiguous; use days or weeks")
            if unit not in UNITS:
                raise DurationError(f"unknown unit {unit!r} in {text!r}")
            factor = UNITS[unit]
            if factor in used:
                raise DurationError(f"unit {unit!r} repeated in {text!r}")
            used.add(factor)
            value += float(num) * factor
            pos = pm.end()
        if pos == 0 or cleaned[pos:].strip():
            raise DurationError(f"{text!r} is not a duration")
    return -value if neg else value


def parse(
    text: str | float | timedelta,
    *,
    default_unit: str | None = None,
    min: str | float | None = None,
    max: str | float | None = None,
    allow_negative: bool = False,
) -> float:
    """Return the duration in seconds."""
    if isinstance(text, timedelta):
        value = text.total_seconds()
    elif isinstance(text, bool):
        raise DurationError("booleans are not durations")
    elif isinstance(text, int | float):
        value = float(text)
    else:
        value = _parse_seconds(text, default_unit)
    if not math.isfinite(value):
        raise DurationError("duration must be finite")
    if value < 0 and not allow_negative:
        raise DurationError(f"{text!r} is negative")
    if min is not None and value < parse(min, default_unit="s", allow_negative=True):
        raise DurationError(f"{text} is below the minimum of {min}")
    if max is not None and value > parse(max, default_unit="s", allow_negative=True):
        raise DurationError(f"{text} is above the maximum of {max}")
    return value


def parse_timedelta(text: str | float | timedelta, **kwargs: object) -> timedelta:
    """Like parse() but returns a datetime.timedelta."""
    return timedelta(seconds=parse(text, **kwargs))  # type: ignore[arg-type]


def duration_type(
    *,
    default_unit: str | None = "s",
    min: str | float | None = None,
    max: str | float | None = None,
) -> Callable[[str], float]:
    """argparse `type=` helper: `p.add_argument("--timeout", type=duration_type(max="5m"))`."""
    import argparse

    def convert(text: str) -> float:
        try:
            return parse(text, default_unit=default_unit, min=min, max=max)
        except DurationError as exc:
            raise argparse.ArgumentTypeError(str(exc)) from None

    return convert


_STEPS = [
    ("w", "week", 604800),
    ("d", "day", 86400),
    ("h", "hour", 3600),
    ("m", "minute", 60),
    ("s", "second", 1),
]


def format_duration(
    seconds: float | timedelta, *, style: str = "compact", largest: str = "d"
) -> str:
    """Format seconds as compact (1h30m), verbose, iso (PT1H30M) or clock (01:30:00)."""
    total = seconds.total_seconds() if isinstance(seconds, timedelta) else float(seconds)
    sign = "-" if total < 0 else ""
    total = abs(total)
    if style == "clock":
        h, rem = divmod(total, 3600)
        mnt, sec = divmod(rem, 60)
        s_txt = f"{sec:06.3f}".rstrip("0").rstrip(".") if sec % 1 else f"{int(sec):02d}"
        if len(s_txt.split(".")[0]) < 2:
            s_txt = "0" + s_txt
        return f"{sign}{int(h):02d}:{int(mnt):02d}:{s_txt}"
    keys = [k for k, _, _ in _STEPS]
    if largest not in keys:
        raise ValueError(f"largest must be one of {keys}")
    steps = _STEPS[keys.index(largest) :]
    parts: list[tuple[str, str, float]] = []
    rem = round(total, 6)
    for short, word, size in steps:
        if size == 1:
            qty = round(rem, 6)
        else:
            qty = rem // size
            rem = round(rem - qty * size, 6)
        if qty:
            parts.append((short, word, qty))
    if style == "iso":
        if not parts:
            return f"{sign}PT0S"
        date = "".join(f"{_num(q)}{s.upper()}" for s, _, q in parts if s in ("w", "d"))
        time = "".join(f"{_num(q)}{s.upper()}" for s, _, q in parts if s in ("h", "m", "s"))
        return f"{sign}P{date}" + (f"T{time}" if time else "")
    if not parts:
        return "0s" if style == "compact" else "0 seconds"
    if style == "compact":
        return sign + "".join(f"{_num(q)}{s}" for s, _, q in parts)
    if style == "verbose":
        words = [f"{_num(q)} {w}{'' if q == 1 else 's'}" for _, w, q in parts]
        return sign + " ".join(words)
    raise ValueError(f"unknown style {style!r}")


def _num(q: float) -> str:
    return str(int(q)) if float(q).is_integer() else f"{q:.6f}".rstrip("0").rstrip(".")
