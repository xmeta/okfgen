import yaml
from typer.testing import CliRunner
from okfgen.cli import app
from okfgen.extractors.sqlite import SQLiteExtractor
from okfgen.writer import OKFWriter
from okfgen.validation import validate_bundle

def test_v03_bundle(sample_db, tmp_path):
    result = CliRunner().invoke(app, ["sqlite", str(sample_db), str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert yaml.safe_load((tmp_path / "index.md").read_text().split("---")[1])["okf_version"] == "0.3"
    for section in ("databases", "tables", "views"):
        assert (tmp_path / section / "index.md").exists()
        assert not (tmp_path / section / "index.md").read_text().startswith("---")
    assert validate_bundle(tmp_path) == []
    contents = [p.read_text() for p in (tmp_path / "tables").glob("*.md") if p.name != "index.md"]
    assert all("generated:" in c and "sources:" in c and "timestamp:" not in c for c in contents)

def test_root_metadata_preserved(sample_db, tmp_path):
    model = SQLiteExtractor(str(sample_db)).extract()
    writer = OKFWriter(str(tmp_path), overwrite=True)
    writer.write(model)
    root = tmp_path / "index.md"
    root.write_text(root.read_text().replace("okf_version:", "x-owner: custom\nokf_version:"))
    writer.write(model)
    assert "x-owner: custom" in root.read_text()

def test_validate_duplicate_and_reserved(tmp_path):
    (tmp_path / "duplicate.md").write_text("---\ntype: Table\ntype: View\n---\n")
    (tmp_path / "log.md").write_text("---\ntype: Log\n---\n")
    assert len(validate_bundle(tmp_path)) == 2

def test_version_flag():
    result = CliRunner().invoke(app, ["--version"])
    assert result.exit_code == 0
    assert result.output.strip() == "0.2.0"
