import sqlite3

DATABASE = "expenses.db"


def get_connection():
    connection = sqlite3.connect(
        DATABASE,
        timeout=15
    )
    connection.row_factory = sqlite3.Row
    return connection


def create_table():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            payment_method TEXT DEFAULT 'Cash',
            expense_type TEXT DEFAULT 'Expense'
        )
    """)

    columns = [
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(expenses)"
        ).fetchall()
    ]

    if "expense_type" not in columns:
        connection.execute("""
            ALTER TABLE expenses
            ADD COLUMN expense_type TEXT DEFAULT 'Expense'
        """)

    if "payment_method" not in columns:
        connection.execute("""
            ALTER TABLE expenses
            ADD COLUMN payment_method TEXT DEFAULT 'Cash'
        """)

    connection.commit()
    connection.close()
