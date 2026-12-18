from okfgen.extractors.sqlite import (
    SQLiteExtractor,
)

from okfgen.writer import (
    OKFWriter,
)


# 出力確認
def test_write_bundle(
    sample_db,
    tmp_path,
):

    extractor = SQLiteExtractor(str(sample_db))

    database = extractor.extract()

    writer = OKFWriter(output_dir=str(tmp_path))

    writer.write(database)

    assert (tmp_path / "index.md").exists()

    assert (tmp_path / "tables").exists()

    assert (tmp_path / "views").exists()


# Table生成
def test_table_file(
    sample_db,
    tmp_path,
):

    extractor = SQLiteExtractor(str(sample_db))

    database = extractor.extract()

    writer = OKFWriter(output_dir=str(tmp_path))

    writer.write(database)

    table_files = list((tmp_path / "tables").glob("*.md"))

    content = table_files[0].read_text()

    assert "database_type: SQLite" in content

    assert "# Schema" in content
