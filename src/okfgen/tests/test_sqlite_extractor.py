from okfgen.extractors.sqlite import SQLiteExtractor


# カラム抽出
def test_extract_columns(
    sample_db,
):

    extractor = SQLiteExtractor(str(sample_db))

    database = extractor.extract()

    customers = next(t for t in database.tables if t.name == "customers")

    assert [c.name for c in customers.columns] == [
        "id",
        "name",
    ]

    assert customers.columns[1].nullable is False


# FK
def test_extract_fk(
    sample_db,
):

    extractor = SQLiteExtractor(str(sample_db))
    database = extractor.extract()
    orders = next(t for t in database.tables if t.name == "orders")
    fk = orders.foreign_keys[0]

    assert fk.columns == ["customer_id"]
    assert fk.referenced_table == "customers"
    assert fk.referenced_columns == ["id"]


# View
def test_extract_views(
    sample_db,
):

    extractor = SQLiteExtractor(str(sample_db))
    database = extractor.extract()

    assert len(database.views) == 1
    assert database.views[0].name == "order_summary"
