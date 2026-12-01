# duration-kit

[![CI](https://github.com/saizul/duration-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/saizul/duration-kit/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/saizul/duration-kit?sort=semver)](https://github.com/saizul/duration-kit/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/saizul/duration-kit?style=social)](https://github.com/saizul/duration-kit/stargazers)

**One small, strict, typed library for the durations people write in configs and CLIs: 1h30m, 90s, PT1H30M, 01:30:00, and back to readable text.**

## Why

Timeouts, cache TTLs, retry windows and cron grace periods all end up as strings like `30s`, `1h30m` or `PT15M`. Most code parses them with a one-off regex that accepts garbage silently. `duration-kit` parses the common formats strictly, gives clear errors and formats the result back.

## Features

- Compact: `1h30m`, `2d4h`, `1.5h`, `250ms`, `1w`
- Words: `2 days 3 hours`, `90 seconds`, `1 hour and 5 minutes`
- ISO 8601: `PT1H30M`, `P1DT2H`, `PT0.5S` (years and months rejected: their length is ambiguous)
- Clock: `01:30:00`, `1:30` (minutes:seconds) and `1:02:03.5`
- Plain numbers with a default unit (`parse("30", default_unit="s")`)
- Format as compact (`1h30m`), verbose (`1 hour 30 minutes`), ISO (`PT1H30M`) or clock (`01:30:00`)
- Bounds: `min`/`max` arguments for config validation; negative values only with `allow_negative=True`
- Returns float seconds or `datetime.timedelta`
- `duration_type(max="5m")` as an argparse `type=` with clean error messages

## Quick start

```python
from duration_kit import parse, parse_timedelta, format_duration

parse("1h30m")  # 5400.0
parse_timedelta("PT15M")  # timedelta(seconds=900)
format_duration(5400, style="verbose")  # '1 hour 30 minutes'
parse("10m", max="5m")  # DurationError: 10m is above the maximum of 5m
```

```bash
duration-kit 1h30m                # 5400
duration-kit 5400 --to verbose     # 1 hour 30 minutes
duration-kit "2 days" --to iso     # P2D
```

## Units

`ms`, `s`, `m`/`min`, `h`, `d`, `w`, plus their word forms (`second(s)`, `minute(s)`, `hour(s)`, `day(s)`, `week(s)`). `m` always means minutes; months are not supported on purpose.

## FAQ

**Why reject `1y`?** A year is 365 or 366 days and a month 28 to 31; silently picking one causes bugs. Use days.

## Install

```bash
pip install git+https://github.com/saizul/duration-kit@v0.1.0
```

Python 3.11+, no runtime dependencies. Wheels and an sdist are attached to each [GitHub release](https://github.com/saizul/duration-kit/releases).

## Roadmap and good first issues

- Pydantic and attrs field helpers in an optional extra
- Microsecond (`us`) unit
- Localised verbose output (Bangla first)
- Rounding options for `format_duration`
- `click` ParamType
- Parse ranges like `5m-10m`
- Benchmarks against other parsers

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Security reports: [SECURITY.md](SECURITY.md).

## License

MIT, Saizul Amin.
