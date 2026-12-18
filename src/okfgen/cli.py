from pathlib import Path

import typer
from importlib.metadata import PackageNotFoundError, version
from okfgen.validation import validate_bundle

from okfgen.extractors.sqlite import SQLiteExtractor
from okfgen.writer import OKFWriter

app = typer.Typer(
    no_args_is_help=True,
    help="Generate OKF bundles from databases.",
)


def _version_callback(value: bool):
    if value:
        try:
            typer.echo(version("okfgen"))
        except PackageNotFoundError:
            from okfgen import __version__
            typer.echo(__version__)
        raise typer.Exit()


@app.callback()
def main(
    version_flag: bool = typer.Option(
        False,
        "--version",
        help="Show version and exit.",
        is_eager=True,
        callback=_version_callback,
    ),
):
    pass


@app.command()
def sqlite(
    database: Path = typer.Argument(
        ...,
        exists=True,
        file_okay=True,
        dir_okay=False,
        readable=True,
        help="SQLite database file.",
    ),
    output: Path = typer.Argument(
        ...,
        help="Output directory for the OKF bundle.",
    ),
    include_views: bool = typer.Option(
        True,
        "--include-views/--no-views",
        help="Include SQLite views in the generated bundle.",
    ),
    include_sql: bool = typer.Option(
        True,
        "--include-sql/--no-sql",
        help="Include SQL definitions for views.",
    ),
    hash_length: int = typer.Option(
        8,
        min=4,
        max=32,
        help="Hash length used for filenames.",
    ),
    overwrite: bool = typer.Option(
        False,
        "--overwrite",
        help="Overwrite existing files.",
    ),
):
    """Generate an OKF bundle from a SQLite database."""
    typer.echo(f"Reading: {database}")

    extractor = SQLiteExtractor(
        sqlite_path=str(database),
        include_views=include_views,
    )
    db_model = extractor.extract()

    typer.echo(f"Found {len(db_model.tables)} tables and {len(db_model.views)} views.")

    writer = OKFWriter(
        output_dir=str(output),
        hash_length=hash_length,
        overwrite=overwrite,
        include_sql=include_sql,
    )
    writer.write(db_model)

    typer.secho(
        f"OKF bundle written to {output}",
        fg=typer.colors.GREEN,
    )


@app.command()
def validate(bundle: Path = typer.Argument(..., help="Existing OKF v0.3 bundle directory.")):
    """Validate structural OKF conformance (not factual accuracy or attestation)."""
    findings = validate_bundle(bundle)
    for path, error in findings:
        typer.echo(f"ERROR {path}: {error}")
    if findings:
        raise typer.Exit(code=1)
    typer.echo("OKF v0.3 structural checks passed.")


if __name__ == "__main__":
    app()
