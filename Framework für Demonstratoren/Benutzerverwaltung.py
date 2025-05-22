import streamlit as st
import pandas as pd
import sqlite3
from Datenbank import create_user_table

class AdminDashboard:
    def __init__(self):
        self.conn = sqlite3.connect("nutzer.db", check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.username_input = ""
        if "admin_view" not in st.session_state:
            st.session_state.admin_view = "add"

    def set_style(self):
        st.markdown("""
        <style>
        .stApp {
            background-color: #ffffff;
        }

        section[data-testid="stSidebar"] {
            background-color: #338022 !important;
        }

        section[data-testid="stSidebar"] * {
            color: white !important;
        }

        .sidebar-button {
            background-color: #ffffff !important;
            color: black !important;
            font-weight: bold;
            font-size: 14px !important;
            padding: 6px 12px !important;
            border-radius: 5px !important;
            margin-bottom: 10px !important;
            width: 100% !important;
        }

        .sidebar-button:hover {
            background-color: #dddddd !important;
        }
        </style>
        """, unsafe_allow_html=True)

    def sidebar(self):
        st.sidebar.title("Welcome")
        st.sidebar.write("**User**")

        # Navigation über Buttons
        if st.sidebar.button("Add user", key="add", help="Add user", type="primary"):
            st.session_state.admin_view = "add"

        if st.sidebar.button("Delete user", key="delete", help="Delete user", type="primary"):
            st.session_state.admin_view = "delete"

        st.sidebar.markdown("""<hr style="margin:10px 0;">""", unsafe_allow_html=True)

        st.sidebar.button("Log out", key="logout", help="Logout", type="primary")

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

    def delete_user_form(self):
        st.subheader("Delete User")

        df = pd.read_sql_query("SELECT id, username FROM users", self.conn)

        if df.empty:
            st.info("No users available.")
            return

        user_to_delete = st.selectbox("Select user", df["username"].tolist())

        if st.button("Delete"):
            self.cursor.execute("DELETE FROM users WHERE username = ?", (user_to_delete,))
            self.conn.commit()
            st.success(f"User '{user_to_delete}' has been deleted.")
            st.rerun()

    def show_user_table(self):
        st.subheader("All Users")
        df = pd.read_sql_query("SELECT id AS ID, username AS Username FROM users", self.conn)
        st.dataframe(df, use_container_width=True)

    def render(self):
        self.set_style()
        self.sidebar()
        st.title("Framework for demonstrators")

        if st.session_state.admin_view == "add":
            self.add_user_form()
        elif st.session_state.admin_view == "delete":
            self.delete_user_form()

        self.show_user_table()

if __name__ == "__main__":
    dashboard = AdminDashboard()
    dashboard.render()
