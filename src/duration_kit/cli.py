"""Command line interface."""

from __future__ import annotations

import argparse
import sys

from . import __version__
from .core import DurationError, format_duration, parse


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="duration-kit", description="Convert human durations.")
    p.add_argument("--version", action="version", version=f"duration-kit {__version__}")
    p.add_argument("duration", nargs="+", help="e.g. 1h30m, PT15M, 01:30:00, '2 days'")
    p.add_argument(
        "--to",
        choices=["seconds", "compact", "verbose", "iso", "clock", "ms"],
        default="seconds",
    )
    p.add_argument("--unit", default="s", help="unit for bare numbers (default s)")
    args = p.parse_args(argv)
    text = " ".join(args.duration)
    try:
        secs = parse(text, default_unit=args.unit, allow_negative=True)
    except DurationError as exc:
        print(f"duration-kit: {exc}", file=sys.stderr)
        return 2
    if args.to == "seconds":
        print(int(secs) if secs.is_integer() else secs)
    elif args.to == "ms":
        print(round(secs * 1000))
    else:
        print(format_duration(secs, style=args.to))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
