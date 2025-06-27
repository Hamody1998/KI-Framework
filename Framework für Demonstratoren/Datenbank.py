import sqlite3
import streamlit as st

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
            creator_email TEXT NOT NULL,
            description TEXT
        )
    """)
    conn.commit()
    conn.close()

def add_asset(asset_name, huggingface_path, asset_type, input_type, output_type, profession, creator_email, description=""):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO assets (
            asset_name, huggingface_path, asset_type,
            input_type, output_type, profession, creator_email, description
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (asset_name, huggingface_path, asset_type, input_type, output_type, profession, creator_email, description))
    conn.commit()
    conn.close()

def get_all_assets():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, asset_name, huggingface_path, asset_type, input_type, output_type, profession, description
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

def get_asset_by_name(asset_name):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, asset_name, huggingface_path, asset_type, input_type, output_type, profession, creator_email, description
        FROM assets
        WHERE asset_name = ?
    """, (asset_name,))
    asset = cursor.fetchone()
    conn.close()
    return asset

def edit_asset_by_name(asset_name, huggingface_path, asset_type, input_type, output_type, profession, description=""):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE assets
        SET huggingface_path = ?,
            asset_type = ?,
            input_type = ?,
            output_type = ?,
            profession = ?,
            description = ?
        WHERE asset_name = ?
    """, (huggingface_path, asset_type, input_type, output_type, profession, description, asset_name))
    conn.commit()
    conn.close()
    return cursor.rowcount > 0  # Gibt True zurück, wenn mindestens eine Zeile aktualisiert wurde

def check_and_repair_database():
    """
    Überprüft und repariert die Datenbankstruktur, falls erforderlich.
    Diese Funktion stellt sicher, dass alle erforderlichen Tabellen und Spalten vorhanden sind.
    """
    conn = connect()
    cursor = conn.cursor()
    
    try:
        # Prüfe, ob die assets-Tabelle existiert und die description-Spalte hat
        cursor.execute("PRAGMA table_info(assets)")
        columns = {column[1]: column for column in cursor.fetchall()}
        
        if 'description' not in columns:
            print("Füge description-Spalte zur assets-Tabelle hinzu...")
            cursor.execute("ALTER TABLE assets ADD COLUMN description TEXT")
            conn.commit()
            print("description-Spalte erfolgreich hinzugefügt.")
        
        # Prüfe, ob alle erforderlichen Spalten vorhanden sind
        required_columns = ['id', 'asset_name', 'huggingface_path', 'asset_type', 
                           'input_type', 'output_type', 'profession', 'creator_email', 'description']
        missing_columns = [col for col in required_columns if col not in columns]
        
        if missing_columns:
            print(f"Es fehlen folgende Spalten: {', '.join(missing_columns)}")
            print("Erstelle eine neue Tabelle mit allen erforderlichen Spalten...")
            
            # Erstelle temporäre Tabelle mit korrekter Struktur
            cursor.execute("""
                CREATE TABLE temp_assets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asset_name TEXT NOT NULL,
                    huggingface_path TEXT NOT NULL,
                    asset_type TEXT,
                    input_type TEXT,
                    output_type TEXT,
                    profession TEXT,
                    creator_email TEXT NOT NULL,
                    description TEXT
                )
            """)
            
            # Kopiere Daten unter Berücksichtigung fehlender Spalten
            existing_columns = list(columns.keys())
            
            # Erstelle dynamische SQL-Anweisung basierend auf vorhandenen Spalten
            select_columns = ', '.join(
                [col if col in existing_columns else f"'' as {col}" 
                 for col in required_columns if col != 'id']
            )
            
            cursor.execute(f"""
                INSERT INTO temp_assets (asset_name, huggingface_path, asset_type, 
                input_type, output_type, profession, creator_email, description)
                SELECT {select_columns} FROM assets
            """)
            
            # Ersetze alte Tabelle durch neue
            cursor.execute("DROP TABLE assets")
            cursor.execute("ALTER TABLE temp_assets RENAME TO assets")
            conn.commit()
            print("Tabelle erfolgreich repariert.")
        else:
            print("Datenbank-Struktur ist korrekt.")
    
    except Exception as e:
        print(f"Fehler bei der Datenbankprüfung: {e}")
    finally:
        conn.close()

def delete_asset_by_id(asset_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM assets WHERE id = ?", (asset_id,))
    conn.commit()
    conn.close()

def render(self):
    self.set_style()
    self.sidebar()
    st.title("User Management")

    if st.session_state.admin_view == "add":
        self.add_user_form()
    elif st.session_state.admin_view == "delete":
        self.delete_user_form()
    elif st.session_state.admin_view == "role":
        self.change_role_form()
    elif st.session_state.admin_view == "asset":
        self.show_asset_table()

    self.show_user_table()  # Optional: nur anzeigen, wenn nicht im Asset-Tab

# Führe die Datenbank-Prüfung beim Import aus
if __name__ == "__main__":
    create_user_table()
    create_asset_table()
    create_example_users()
    check_and_repair_database()
    print("Datenbankprüfung abgeschlossen.")