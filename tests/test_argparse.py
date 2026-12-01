import argparse

import pytest

from duration_kit import duration_type


def make():
    p = argparse.ArgumentParser()
    p.add_argument("--timeout", type=duration_type(max="5m"), default="30s")
    return p


def test_parses_value():
    assert make().parse_args(["--timeout", "1m30s"]).timeout == 90


def test_bare_number_uses_seconds():
    assert make().parse_args(["--timeout", "45"]).timeout == 45


def test_error_message(capsys):
    with pytest.raises(SystemExit):
        make().parse_args(["--timeout", "10m"])
    assert "above the maximum" in capsys.readouterr().err
