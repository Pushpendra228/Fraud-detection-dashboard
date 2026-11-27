
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "transactions.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_table():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            is_fraud INTEGER NOT NULL DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


def add_transaction(date, category, amount, is_fraud):
    conn = get_connection()

    conn.execute("""
        INSERT INTO transactions (date, category, amount, is_fraud)
        VALUES (?, ?, ?, ?)
    """, (date, category, amount, is_fraud))

    conn.commit()
    conn.close()


def delete_transaction(transaction_id):
    conn = get_connection()

    conn.execute(
        "DELETE FROM transactions WHERE transaction_id = ?",
        (transaction_id,)
    )

    conn.commit()
    conn.close()


def update_transaction(transaction_id, date, category, amount, is_fraud):
    conn = get_connection()

    conn.execute("""
        UPDATE transactions
        SET date = ?, category = ?, amount = ?, is_fraud = ?
        WHERE transaction_id = ?
    """, (date, category, amount, is_fraud, transaction_id))

    conn.commit()
    conn.close()