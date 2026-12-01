from duration_kit.cli import main


def test_seconds(capsys):
    assert main(["1h30m"]) == 0
    assert capsys.readouterr().out.strip() == "5400"


def test_words_and_formats(capsys):
    assert main(["2", "days", "--to", "iso"]) == 0
    assert capsys.readouterr().out.strip() == "P2D"
    assert main(["5400", "--to", "verbose"]) == 0
    assert capsys.readouterr().out.strip() == "1 hour 30 minutes"
    assert main(["1.5s", "--to", "ms"]) == 0
    assert capsys.readouterr().out.strip() == "1500"


def test_fraction_output(capsys):
    assert main(["250ms"]) == 0
    assert capsys.readouterr().out.strip() == "0.25"


def test_unit_flag(capsys):
    assert main(["3", "--unit", "m"]) == 0
    assert capsys.readouterr().out.strip() == "180"


def test_error(capsys):
    assert main(["1y"]) == 2
    assert "ambiguous" in capsys.readouterr().err
