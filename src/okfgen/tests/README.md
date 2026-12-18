# テスト戦略

```
SQLite DB
    ↓
SQLiteExtractor
    ↓
Database Model
    ↓
OKFWriter
    ↓
knowledge/
    ↓
CLI
```

に対して、

```
Unit Test
Integration Test
CLI Test
```

を実施します。

# 将来的に追加するテスト

**複合FK。**
```
FOREIGN KEY(a,b)
REFERENCES parent(x,y)
```
**危険な名前。**
```
CREATE TABLE "foo|bar"(...)
```

**ViewのSQL。**
```
CREATE VIEW ...
```

**SQLite内部テーブル。**
```
sqlite_sequence
sqlite_stat1
```