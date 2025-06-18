import sqlite3

def connect():
    return sqlite3.connect("nutzer.db")


def create_user_table():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()
    create_default_admin()

def create_default_admin():
    conn = connect()
    cursor = conn.cursor()
    email = "admin@demo.de"
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    if cursor.fetchone() is None:
        cursor.execute("""
            INSERT INTO users (first_name, last_name, email, password, role)
            VALUES (?, ?, ?, ?, ?)
        """, ("Admin", "Account", email, "1234", "admin"))
        conn.commit()
    conn.close()

def add_user(first_name, last_name, email, password, role):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO users (first_name, last_name, email, password, role)
        VALUES (?, ?, ?, ?, ?)
    """, (first_name, last_name, email, password, role))
    conn.commit()
    conn.close()

def user_exists(email):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    result = cursor.fetchone()
    conn.close()
    return result is not None

def get_user_by_email(email):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()
    return user

def update_user_role(email, new_role):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET role = ? WHERE email = ?", (new_role, email))
    conn.commit()
    conn.close()

def create_example_users():
    users = [
        ("Normal", "Benutzer", "user@demo.de", "1234", "user"),
        ("KI", "Experte", "expert@demo.de", "1234", "expert"),
    ]

    conn = connect()
    cursor = conn.cursor()

    for first_name, last_name, email, password, role in users:
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO users (first_name, last_name, email, password, role)
                VALUES (?, ?, ?, ?, ?)
            """, (first_name, last_name, email, password, role))
            print(f"Benutzer '{email}' wurde erstellt.")
        else:
            print(f"Benutzer '{email}' existiert bereits.")

    conn.commit()
    conn.close()


def create_asset_table():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_name TEXT NOT NULL,
            huggingface_path TEXT NOT NULL,
            asset_type TEXT,
            input_type TEXT,
            output_type TEXT,
            profession TEXT,
            creator_email TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def add_asset(asset_name, huggingface_path, asset_type, input_type, output_type, profession, creator_email):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO assets (
            asset_name, huggingface_path, asset_type,
            input_type, output_type, profession, creator_email
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (asset_name, huggingface_path, asset_type, input_type, output_type, profession, creator_email))
    conn.commit()
    conn.close()

def get_all_assets():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, asset_name, huggingface_path, asset_type, input_type, output_type, profession
        FROM assets
    """)
    results = cursor.fetchall()
    conn.close()
    return results

def delete_asset_by_name(asset_name):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM assets WHERE asset_name = ?", (asset_name,))
    conn.commit()
    conn.close()
