# Contributing to duration-kit

Thanks for helping out.

## Development setup

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
ruff check . && ruff format --check . && mypy && pytest
```

All four must pass; CI runs them on Python 3.11, 3.12 and 3.13. Tests never touch the network.

## Pull requests

- One change per PR, with a test.
- Update `CHANGELOG.md` under *Unreleased*.
- Keep the library dependency-free.

## Good first issues

- Pydantic and attrs field helpers in an optional extra
- `argparse` type helper `duration_type(min=..., max=...)`
- Microsecond (`us`) unit
- Localised verbose output (Bangla first)
- Rounding options for `format_duration`
- `click` ParamType
- Parse ranges like `5m-10m`
- Benchmarks against other parsers
