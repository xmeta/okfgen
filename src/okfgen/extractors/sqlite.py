# 利用例
# ```
# extractor = SQLiteExtractor(
#     "sample.db"
# )
# database = extractor.extract()
# print(database.name)
# for table in database.tables:
#     print(table.name)
#     for column in table.columns:
#         print(
#             column.name,
#             column.type,
#         )
#     for fk in table.foreign_keys:
#         print(
#             fk.columns,
#             "->",
#             fk.referenced_table,
#             fk.referenced_columns,
#         )
# ```

from collections import defaultdict
from pathlib import Path
import sqlite3

from okfgen.models import (
    Column,
    Database,
    ForeignKey,
    Table,
    View,
)


class SQLiteExtractor:
    def __init__(
        self,
        sqlite_path: str,
        include_views: bool = True,
    ):
        self.sqlite_path = sqlite_path
        self.include_views = include_views

    def extract(self) -> Database:
        conn = sqlite3.connect(Path(self.sqlite_path).resolve().as_uri() + "?mode=ro", uri=True)

        try:
            conn.row_factory = sqlite3.Row

            db = Database(
                name=Path(self.sqlite_path).stem,
                path=str(Path(self.sqlite_path).resolve()),
            )

            db.tables = self._extract_tables(conn)

            if self.include_views:
                db.views = self._extract_views(conn)

            return db

        finally:
            conn.close()

    # テーブル抽出
    def _extract_tables(
        self,
        conn: sqlite3.Connection,
    ) -> list[Table]:

        rows = conn.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type='table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        ).fetchall()

        tables = []

        for row in rows:
            name = row["name"]

            columns = self._extract_columns(
                conn,
                name,
            )

            foreign_keys = self._extract_foreign_keys(
                conn,
                name,
            )

            tables.append(
                Table(
                    name=name,
                    columns=columns,
                    foreign_keys=foreign_keys,
                )
            )

        return tables

    # カラム抽出
    def _extract_columns(
        self,
        conn: sqlite3.Connection,
        table_name: str,
    ) -> list[Column]:

        escaped = table_name.replace(
            '"',
            '""',
        )

        rows = conn.execute(
            f'''
            PRAGMA table_info(
                "{escaped}"
            )
            '''
        ).fetchall()

        columns = []

        for row in rows:
            columns.append(
                Column(
                    name=row["name"],
                    type=row["type"] or "",
                    nullable=not bool(row["notnull"]) and not bool(row["pk"]),
                    primary_key=bool(row["pk"]),
                    default=row["dflt_value"],
                )
            )

        return columns

    # 外部キー抽出（複合キー対応）
    def _extract_foreign_keys(
        self,
        conn: sqlite3.Connection,
        table_name: str,
    ) -> list[ForeignKey]:

        escaped = table_name.replace(
            '"',
            '""',
        )

        rows = conn.execute(
            f'''
            PRAGMA foreign_key_list(
                "{escaped}"
            )
            '''
        ).fetchall()

        grouped = defaultdict(list)

        for row in rows:
            grouped[row["id"]].append(row)

        foreign_keys = []

        for group in grouped.values():
            group.sort(key=lambda r: r["seq"])

            foreign_keys.append(
                ForeignKey(
                    columns=[r["from"] for r in group],
                    referenced_table=group[0]["table"],
                    referenced_columns=[r["to"] for r in group],
                )
            )

        return foreign_keys

    # View抽出
    def _extract_views(
        self,
        conn: sqlite3.Connection,
    ) -> list[View]:

        rows = conn.execute(
            """
            SELECT
                name,
                sql
            FROM sqlite_master
            WHERE type='view'
            ORDER BY name
            """
        ).fetchall()

        views = []

        for row in rows:
            views.append(
                View(
                    name=row["name"],
                    sql=row["sql"] or "",
                )
            )
        return views
