from typer.testing import (
    CliRunner,
)

from okfgen.cli import app

runner = CliRunner()


# 正常系
def test_cli(
    sample_db,
    tmp_path,
):

    result = runner.invoke(
        app,
        [
            "sqlite",
            str(sample_db),
            str(tmp_path),
        ],
    )

    assert result.exit_code == 0

    assert "OKF bundle written" in result.stdout


# DBなし
def test_missing_db():

    result = runner.invoke(
        app,
        [
            "sqlite",
            "missing.db",
            "out",
        ],
    )

    assert result.exit_code != 0
