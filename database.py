import sqlite3

def create_database():
    conn = sqlite3.connect("expense_tracker.db")

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            transaction_type TEXT NOT NULL,
            category TEXT NOT NULL,
            transaction_date TEXT NOT NULL
        )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS budgets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        month TEXT NOT NULL,
        amount REAL NOT NULL
    )
""")
    cursor.execute("""
     CREATE TABLE IF NOT EXISTS users (
         id INTEGER PRIMARY KEY AUTOINCREMENT,
         username TEXT NOT NULL,
         email TEXT NOT NULL UNIQUE,
         password TEXT NOT NULL
        )
    """)
    
    cursor.execute("PRAGMA table_info(transactions)")
    columns = [column[1] for column in cursor.fetchall()]

    if 'user_id' not in columns:
        cursor.execute(
            "ALTER TABLE transactions ADD COLUMN user_id INTEGER"
        )

    
    cursor.execute("PRAGMA table_info(budgets)")
    columns = [column[1] for column in cursor.fetchall()]

    if 'user_id' not in columns:
        cursor.execute(
            "ALTER TABLE budgets ADD COLUMN user_id INTEGER"
        )
    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_database()
    print("Database created successfully!")