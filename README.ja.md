# okfgen

リレーショナルデータベースから Open Knowledge Format (OKF) バンドルを生成します。

`okfgen` はデータベースからメタデータを抽出し、エージェントやドキュメント向けのナビゲート可能な Markdown 知識バンドルに変換します。

主な用途:

- AI エージェント
- RAG パイプライン
- ドキュメントポータル
- Git リポジトリ
- 人によるデータ資産の探索

現在サポートしているデータベース:

- SQLite

今後のサポート予定:

- PostgreSQL
- BigQuery
- Snowflake

---

# 機能

- SQLite テーブルの抽出
- SQLite ビューの抽出
- テーブルスキーマのドキュメント化
- 外部キー関係の記載
- ビュー定義の保持
- GitHub フレンドリーな相対リンク生成
- 再現可能なファイル名の生成
- YAML と Markdown の安全なエスケープ
- CLI ファースト設計
- 自動テスト

---

# インストール

## PyPI から

```bash
pip install okfgen
```

## ソースから

```bash
git clone https://github.com/yourname/okfgen.git

cd okfgen

pip install .
```

開発用インストール:

```bash
pip install -e ".[dev]"
```

---

# クイックスタート

`shop.db` のような SQLite ファイルがあるとします。

OKF バンドルを生成するには:

```bash
okfgen sqlite shop.db knowledge
```

出力例:

```text
Reading: shop.db
Found 12 tables and 3 views.
OKF bundle written to knowledge
```

---

# 生成されるバンドル構成例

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

# 例

SQLite の例:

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

生成:

```bash
okfgen sqlite example.db knowledge
```

---

# 生成されるテーブルドキュメント例

```markdown
---
type: Table
database_type: SQLite
title: orders
resource: file:///example.db#orders
timestamp: 2026-06-16T00:00:00+00:00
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

# 生成されるビューのドキュメント例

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

# CLI リファレンス

```bash
okfgen sqlite DATABASE OUTPUT
```

引数:

| 引数 | 説明 |
|---|---|
| `DATABASE` | SQLite データベースファイル |
| `OUTPUT` | 出力ディレクトリ |

オプション:

| オプション | 説明 |
|---|---|
| `--include-views` | ビューを含める |
| `--no-views` | ビューを除外する |
| `--include-sql` | ビューの SQL 定義を含める |
| `--no-sql` | ビューの SQL 定義を除外する |
| `--hash-length INTEGER` | ファイル名に使うハッシュ長 |
| `--overwrite` | 既存ファイルを上書きする |
| `--version` | バージョンを表示する |

---

# 使い方の例

バンドル生成:

```bash
okfgen sqlite shop.db knowledge
```

ビューを除外:

```bash
okfgen sqlite shop.db knowledge \
    --no-views
```

SQL 定義を除外:

```bash
okfgen sqlite shop.db knowledge \
    --no-sql
```

より長いハッシュ:

```bash
okfgen sqlite shop.db knowledge \
    --hash-length 12
```

---

# 設計方針

## データベンダー非依存

概念はベンダーに依存しない型を使います:

```yaml
type: Table
database_type: SQLite
```

これは将来的に PostgreSQL や BigQuery などを追加しても下流の利用者に影響を与えません。

---

## 相対リンク

リンクはすべて相対パスを使います:

```markdown
../tables/orders-1234abcd.md
```

これにより:

- GitHub
- ZIP アーカイブ
- 静的サイトジェネレータ

での互換性が保たれます。

---

## 再現可能なファイル名

ファイル名は安全な名前 + SHA256 ハッシュで生成されます。

例:

```text
orders-0f4c7a12.md
```

これにより衝突を防ぎます。

---

# 開発

テスト実行:

```bash
pytest src/okfgen/tests
```

カバレッジ:

```bash
pytest --cov=okfgen
```

Lint:

```bash
ruff check .
```

フォーマット:

```bash
ruff format .
```

---

# ロードマップ

## v0.2

- PostgreSQL サポート
- 複合主キーの例
- テーブル統計
- サンプル行

## v0.3

- BigQuery サポート
- Snowflake サポート
- JSON 出力

## v0.4

- HTML ライター
- MkDocs 統合
- Mermaid ER 図

## v1.0

- OKF 仕様の安定化
- プラグインアーキテクチャ
- 拡張 API

---

# 貢献

貢献は歓迎します。

大きな変更を行う前に issue を開いてください。

バグ報告時には以下を含めてください:

- okfgen バージョン
- Python バージョン
- データベース種別
- 再現手順

---

# ライセンス

MIT ライセンス

---

# 謝辞

Open Knowledge Format (OKF) イニシアチブと、構造化知識を人と AI の両方にアクセスしやすくする取り組みに触発されました。
