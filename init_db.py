import sqlite3
import os

def initialize_db(db_path="race_data.db"):
    if os.path.exists(db_path):
        print(f"📦 既存のデータベースを使用します → {db_path}")
    else:
        print(f"🧱 新しいデータベースを作成します → {db_path}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS race_conditions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            venue TEXT NOT NULL,
            cushion REAL,
            turf_moisture REAL,
            dirt_moisture REAL
        )
    """)

    conn.commit()
    conn.close()
    print("✅ データベース初期化が完了しました")

if __name__ == "__main__":
    initialize_db()