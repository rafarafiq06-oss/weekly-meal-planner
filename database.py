import sqlite3

DB_NAME = "meals.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS meals (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            week_key   TEXT    NOT NULL,
            day_index  INTEGER NOT NULL,
            meal_type  TEXT    NOT NULL,
            name       TEXT    NOT NULL,
            cooked     INTEGER NOT NULL DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


def get_week_meals(week_key: str):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM meals WHERE week_key = ?", (week_key,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def upsert_meal(week_key: str, day_index: int, meal_type: str, name: str):
    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM meals WHERE week_key=? AND day_index=? AND meal_type=?",
        (week_key, day_index, meal_type)
    ).fetchone()
    if existing:
        conn.execute(
            "UPDATE meals SET name=?, cooked=0 WHERE id=?",
            (name, existing["id"])
        )
        row_id = existing["id"]
    else:
        cur = conn.execute(
            "INSERT INTO meals (week_key, day_index, meal_type, name) VALUES (?,?,?,?)",
            (week_key, day_index, meal_type, name)
        )
        row_id = cur.lastrowid
    conn.commit()
    row = conn.execute("SELECT * FROM meals WHERE id=?", (row_id,)).fetchone()
    conn.close()
    return dict(row)


def toggle_cooked(meal_id: int):
    conn = get_connection()
    conn.execute("UPDATE meals SET cooked = 1 - cooked WHERE id=?", (meal_id,))
    conn.commit()
    row = conn.execute("SELECT * FROM meals WHERE id=?", (meal_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def delete_meal(meal_id: int):
    conn = get_connection()
    affected = conn.execute("DELETE FROM meals WHERE id=?", (meal_id,)).rowcount
    conn.commit()
    conn.close()
    return affected > 0