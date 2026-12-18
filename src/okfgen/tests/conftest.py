import sqlite3

import pytest


@pytest.fixture
def sample_db(tmp_path):

    db = tmp_path / "sample.db"

    conn = sqlite3.connect(db)

    conn.executescript(
        """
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
        """
    )

    conn.commit()

    conn.close()

    return db
