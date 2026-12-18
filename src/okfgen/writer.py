from datetime import datetime, timezone
from pathlib import Path

import yaml

from okfgen.models import Database
from okfgen.utils import filename_for, escape_md


class OKFWriter:
    def __init__(
        self,
        output_dir: str,
        hash_length: int = 8,
        overwrite: bool = False,
        include_sql: bool = True,
    ):
        self.root = Path(output_dir)
        self.hash_length = hash_length
        self.overwrite = overwrite
        self.include_sql = include_sql

    def _timestamp(self) -> str:
        return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    def _write_markdown(self, path: Path, frontmatter: dict, body: str):
        content = (
            "---\n"
            + yaml.safe_dump(frontmatter, allow_unicode=True, sort_keys=False)
            + "---\n\n"
            + body
        )
        if self.overwrite or not path.exists():
            path.write_text(content, encoding="utf-8")

    def _write_raw(self, path: Path, content: str):
        if path.exists() and not self.overwrite:
            raise FileExistsError(f"{path} already exists")
        path.write_text(content, encoding="utf-8")

    def write(self, database: Database):
        self._prepare_directories()

        db_filename = filename_for(database.name, self.hash_length)

        table_files = {
            table.name: filename_for(table.name, self.hash_length)
            for table in database.tables
        }

        view_files = {
            view.name: filename_for(view.name, self.hash_length)
            for view in database.views
        }

        self._write_database(database, db_filename, table_files, view_files)
        self._write_tables(database, db_filename, table_files)
        self._write_views(database, db_filename, view_files)
        self._write_indexes(database, db_filename, table_files, view_files)

    def _prepare_directories(self):
        for directory in [
            self.root,
            self.root / "databases",
            self.root / "tables",
            self.root / "views",
        ]:
            directory.mkdir(parents=True, exist_ok=True)

    def _write_database(self, database, db_filename, table_files, view_files):
        frontmatter = {
            "type": "Database",
            "database_type": "SQLite",
            "title": database.name,
            "resource": Path(database.path).resolve().as_uri(),
            "timestamp": self._timestamp(),
        }

        body = []

        if database.tables:
            body.append("# Tables\n")
            for table in database.tables:
                filename = table_files[table.name]
                body.append(f"[{escape_md(table.name)}](../tables/{filename}.md)")

        if database.views:
            body.append("\n# Views\n")
            for view in database.views:
                filename = view_files[view.name]
                body.append(f"[{escape_md(view.name)}](../views/{filename}.md)")

        self._write_markdown(
            self.root / "databases" / f"{db_filename}.md",
            frontmatter,
            "\n".join(body),
        )

    def _write_tables(self, database, db_filename, table_files):
        for table in database.tables:
            frontmatter = {
                "type": "Table",
                "database_type": "SQLite",
                "title": table.name,
                "resource": f"{Path(database.path).resolve().as_uri()}#{table.name}",
                "timestamp": self._timestamp(),
            }

            body = []
            body.append(
                f"Part of [{escape_md(database.name)}](../databases/{db_filename}.md)."
            )
            body.append("\n# Schema\n")
            body.append("| Column | Type | Nullable | PK | Default |")
            body.append("|---|---|---|---|---|")

            for column in table.columns:
                nullable = "Yes" if column.nullable else "No"
                pk = "Yes" if column.primary_key else ""
                default = escape_md(column.default) if column.default else ""
                body.append(
                    f"| `{escape_md(column.name)}` "
                    f"| {escape_md(column.type)} "
                    f"| {nullable} "
                    f"| {pk} "
                    f"| `{default}` |"
                )

            if table.foreign_keys:
                body.append("\n# Relationships\n")
                for fk in table.foreign_keys:
                    target = table_files[fk.referenced_table]
                    source_cols = ", ".join(f"`{escape_md(c)}`" for c in fk.columns)
                    target_cols = ", ".join(f"`{escape_md(c)}`" for c in fk.referenced_columns)
                    body.append(
                        f"- ({source_cols}) references "
                        f"[{escape_md(fk.referenced_table)}]"
                        f"(../tables/{target}.md) ({target_cols})"
                    )

            body.append("\n# Examples\n")
            body.append("```sql")
            body.append(f'SELECT *\nFROM "{table.name}"\nLIMIT 10;')
            body.append("```")

            filename = table_files[table.name]
            self._write_markdown(
                self.root / "tables" / f"{filename}.md",
                frontmatter,
                "\n".join(body),
            )

    def _write_views(self, database, db_filename, view_files):
        for view in database.views:
            frontmatter = {
                "type": "View",
                "database_type": "SQLite",
                "title": view.name,
                "resource": f"{Path(database.path).resolve().as_uri()}#{view.name}",
                "timestamp": self._timestamp(),
            }

            body = []
            body.append(f"Part of [{database.name}](../databases/{db_filename}.md).")

            if self.include_sql and view.sql:
                body.append("\n# Definition\n")
                body.append("```sql")
                body.append(view.sql)
                body.append("```")

            filename = view_files[view.name]
            self._write_markdown(
                self.root / "views" / f"{filename}.md",
                frontmatter,
                "\n".join(body),
            )

    def _write_indexes(self, database, db_filename, table_files, view_files):
        self._write_root_index(database, view_files)
        self._write_database_index(database, db_filename)
        self._write_table_index(database, table_files)

        if database.views:
            self._write_view_index(database, view_files)

    def _write_root_index(self, database, view_files):
        body = [
            "---",
            'okf_version: "0.1"',
            "---",
            "",
            "# Knowledge Bundle",
            "",
            "- [Databases](databases/index.md)",
            "- [Tables](tables/index.md)",
        ]
        if view_files:
            body.append("- [Views](views/index.md)")

        self._write_raw(self.root / "index.md", "\n".join(body))

    def _write_database_index(self, database, db_filename):
        body = [
            "# Databases",
            "",
            f"- [{database.name}]({db_filename}.md)",
        ]
        self._write_raw(self.root / "databases" / "index.md", "\n".join(body))

    def _write_table_index(self, database, table_files):
        body = ["# Tables", ""]
        for table in database.tables:
            filename = table_files[table.name]
            body.append(f"- [{table.name}]({filename}.md)")
        self._write_raw(self.root / "tables" / "index.md", "\n".join(body))

    def _write_view_index(self, database, view_files):
        body = ["# Views", ""]
        for view in database.views:
            filename = view_files[view.name]
            body.append(f"- [{view.name}]({filename}.md)")
        self._write_raw(self.root / "views" / "index.md", "\n".join(body))
