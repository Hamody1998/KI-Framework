import streamlit as st
import pandas as pd
import sqlite3

class AdminDashboard:
    def __init__(self):
        self.conn = sqlite3.connect("nutzer.db", check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.init_db()
        self.username_input = ""
        self.navigation = "Add user"

    def init_db(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE
            )
        """)
        self.conn.commit()

    def set_style(self):
        st.markdown("""
            <style>
            .stApp { background-color: #338022; }
            .css-1d391kg { background-color: #226611 !important; }
            </style>
        """, unsafe_allow_html=True)

    def sidebar(self):
        st.sidebar.title("Welcome")
        st.sidebar.write("**User**")
        self.navigation = st.sidebar.radio("Navigation", ["Add user", "Delete user"])
        st.sidebar.button("Log out")

    def add_user_form(self):
        st.subheader("Add User")
        with st.form(key="add_user_form"):
            self.username_input = st.text_input("Username")
            submit = st.form_submit_button("Add")
            if submit and self.username_input.strip():
                try:
                    self.cursor.execute(
                        "INSERT INTO users (username) VALUES (?)",
                        (self.username_input.strip(),)
                    )
                    self.conn.commit()
                    st.success(f"User '{self.username_input}' has been added.")
                except sqlite3.IntegrityError:
                    st.error("User already exists.")

    def show_user_table(self):
        st.subheader("All Users")
        df = pd.read_sql_query("SELECT id AS ID, username AS Username FROM users", self.conn)
        st.dataframe(df, use_container_width=True)

    def render(self):
        self.set_style()
        self.sidebar()
        st.title("Framework for demonstrators ")
        if self.navigation == "Add user":
            self.add_user_form()
        self.show_user_table()


#  Startpunkt
if __name__ == "__main__":
    dashboard = AdminDashboard()
    dashboard.render()
