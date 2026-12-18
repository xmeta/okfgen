# okfgen

Generate **Open Knowledge Format v0.3** knowledge bundles from SQLite databases.

`okfgen` extracts metadata from databases and converts it into a navigable Markdown knowledge bundle suitable for:

- AI Agents
- RAG pipelines
- Documentation portals
- Git repositories
- Human exploration of data assets

Currently supported:

- SQLite

Planned support:

- PostgreSQL
- BigQuery
- Snowflake

---

# Features

- Extract SQLite tables
- Extract SQLite views
- Document table schemas
- Document foreign key relationships
- Preserve view definitions
- Generate GitHub-friendly relative links
- Generate deterministic filenames
- Escape YAML and Markdown safely
- CLI-first design
- Automated tests

---

# Installation

## From PyPI (when published)

```bash
pip install okfgen
```

## From source

```bash
git clone https://github.com/xmeta/okfgen.git

cd okfgen

pip install .
```

Development installation:

```bash
pip install -e ".[dev]"
```

---

# Quick Start

Suppose you have:

```text
shop.db
```

Generate an OKF bundle:

```bash
okfgen sqlite shop.db knowledge
```

Output:

```text
Reading: shop.db
Found 12 tables and 3 views.
OKF bundle written to knowledge
```

---

# Generated Bundle

```text
knowledge/
├── index.md
├── databases/
│   ├── index.md
│   └── shop-a1b2c3d4.md
├── tables/
│   ├── customers-0123abcd.md
│   ├── orders-5678efgh.md
│   └── ...
└── views/
    ├── order_summary-89abcdef.md
    └── ...
```

---

# Example

SQLite:

```sql
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    total REAL,

    FOREIGN KEY(customer_id)
    REFERENCES customers(id)
);

CREATE VIEW order_summary AS
SELECT
    customer_id,
    COUNT(*) AS order_count
FROM orders
GROUP BY customer_id;
```

Generate:

```bash
okfgen sqlite example.db knowledge
```

---

# Generated Table Document

```markdown
---
type: Table
database_type: SQLite
title: orders
resource: file:///example.db#orders
generated: {by: "process:okfgen", at: "2026-12-18T00:00:00Z"}
---

Part of [example](../databases/example-a1b2c3d4.md).

# Schema

| Column | Type | Nullable | PK | Default |
|---|---|---|---|---|
| `id` | INTEGER | No | Yes | `` |
| `customer_id` | INTEGER | Yes |  | `` |
| `total` | REAL | Yes |  | `` |

# Relationships

- (`customer_id`) references
  [customers](../tables/customers-1234abcd.md)
  (`id`)

# Examples

```sql
SELECT *
FROM "orders"
LIMIT 10;
```
```

---

# Generated View Document

```markdown
---
type: View
database_type: SQLite
title: order_summary
timestamp: 2026-06-16T00:00:00+00:00
---

Part of
[example](../databases/example-a1b2c3d4.md).

# Definition

```sql
SELECT
    customer_id,
    COUNT(*) AS order_count
FROM orders
GROUP BY customer_id
```
```

---

# CLI Reference

```bash
okfgen sqlite DATABASE OUTPUT
```

Arguments:

| Argument | Description |
|---|---|
| `DATABASE` | SQLite database file |
| `OUTPUT` | Output directory |

Options:

| Option | Description |
|---|---|
| `--include-views` | Include views |
| `--no-views` | Exclude views |
| `--include-sql` | Include view SQL |
| `--no-sql` | Exclude view SQL |
| `--hash-length INTEGER` | Filename hash length |
| `--overwrite` | Overwrite existing files |
| `--version` | Show version |

---

# Examples

Generate bundle:

```bash
okfgen sqlite shop.db knowledge
```

Exclude views:

```bash
okfgen sqlite shop.db knowledge \
    --no-views
```

Exclude SQL definitions:

```bash
okfgen sqlite shop.db knowledge \
    --no-sql
```

Longer hashes:

```bash
okfgen sqlite shop.db knowledge \
    --hash-length 12
```

---

# Design Principles

## Database Vendor Independence

Concepts use vendor-neutral types:

```yaml
type: Table
database_type: SQLite
```

instead of:

```yaml
type: SQLite Table
```

This enables future support for:

- PostgreSQL
- BigQuery
- Snowflake

without changing downstream consumers.

---

## Relative Links

All links use relative paths:

```markdown
../tables/orders-1234abcd.md
```

instead of:

```markdown
/tables/orders.md
```

This ensures compatibility with:

- GitHub
- ZIP archives
- Static site generators

---

## Deterministic Filenames

Filenames are generated as:

```text
safe_name + SHA256 hash
```

Example:

```text
orders-0f4c7a12.md
```

This prevents collisions between:

```text
user/profile
user-profile
user profile
```

---

# Development

Run tests:

```bash
pytest src/okfgen/tests
```

Coverage:

```bash
pytest --cov=okfgen
```

Linting:

```bash
ruff check .
```

Formatting:

```bash
ruff format .
```

---

# Roadmap

## v0.2

- PostgreSQL support
- Composite primary key examples
- Table statistics
- Sample rows

## v0.3

- BigQuery support
- Snowflake support
- JSON output

## v0.4

- HTML writer
- MkDocs integration
- Mermaid ER diagrams

## v1.0

- Stable OKF specification support
- Plugin architecture
- Extension API

---

# Contributing

Contributions are welcome.

Please open an issue before implementing major changes.

For bug reports, include:

- okfgen version
- Python version
- Database type
- Reproduction steps

---

# License

MIT License.

---

# Acknowledgements

Inspired by the Open Knowledge Format (OKF) initiative and the broader effort to make structured knowledge accessible to both humans and AI systems.

## OKF v0.3 compatibility

Generated concepts include a `generated` event and a `sources` provenance entry for the SQLite schema. No `verified` event is fabricated; schema extraction is not independent verification. Root metadata is preserved with `--overwrite`. Use `okfgen validate knowledge` for structural checks. Full trust-tier evaluation, attestation execution and other database engines are not implemented. The filename hash distinguishes colliding normalized names.


### uv quick start

```bash
uv sync --group dev
uv run okfgen --version
uv run okfgen sqlite sample.db knowledge
uv run okfgen validate knowledge
uv run pytest
```
