import streamlit as st
import pandas as pd
from Datenbank import connect, update_user_role

class AdminDashboard:
    def __init__(self):
        self.conn = connect()
        self.cursor = self.conn.cursor()
        if "admin_view" not in st.session_state:
            st.session_state.admin_view = "add"

    def set_style(self):
        st.markdown("""
        <style>
        /* Sidebar Hintergrund */
        section[data-testid="stSidebar"] {
            background-color: #338022 !important;
        }

        /* Sidebar Schriftfarbe */
        section[data-testid="stSidebar"] * {
            color: white !important;
        }

        /* Sidebar-Buttons */
        section[data-testid="stSidebar"] button {
            background-color: #ffffff !important;
            color: #333333 !important;
            font-weight: bold !important;
            border: 2px solid #ffffff !important;
            border-radius: 8px !important;
            padding: 12px 20px !important;
            margin: 8px 0px !important;
            width: 100% !important;
            transition: all 0.3s ease !important;
        }

        section[data-testid="stSidebar"] button:hover {
            background-color: #f0f0f0 !important;
            border-color: #cccccc !important;
            transform: translateY(-2px) !important;
            box-shadow: 0 4px 8px rgba(0,0,0,0.2) !important;
        }

        /* Hauptbereichs-Buttons */
        div.stButton > button {
            background-color: #338022 !important;
            color: white !important;
            font-weight: bold !important;
            border: 2px solid #338022 !important;
            border-radius: 8px !important;
            padding: 12px 30px !important;
            margin-top: 10px !important;
            transition: all 0.3s ease !important;
        }

        div.stButton > button:hover {
            background-color: #2a6b1c !important;
            border-color: #2a6b1c !important;
            transform: translateY(-2px) !important;
            box-shadow: 0 4px 8px rgba(0,0,0,0.2) !important;
        }

        /* Sidebar Überschriften */
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: white !important;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.3) !important;
        }

        /* Collapse-Button grün, Pfeil weiß */
        button[title="Collapse sidebar"] {
            background-color: #338022 !important;
            border: none !important;
            border-radius: 8px !important;
        }

        button[title="Collapse sidebar"] svg {
            stroke: white !important;
            fill: white !important;
        }
        </style>
        """, unsafe_allow_html=True)

    def sidebar(self):
        st.sidebar.title("Admin menu")
        st.sidebar.write("Navigation")

        if st.sidebar.button("Add user", key="add"):
            st.session_state.admin_view = "add"

        if st.sidebar.button("Delete user", key="delete"):
            st.session_state.admin_view = "delete"

        st.sidebar.markdown("""<hr style="margin:10px 0;">""", unsafe_allow_html=True)
        st.sidebar.button("logout", key="logout")

    def add_user_form(self):
        st.subheader("Add user")
        with st.form(key="add_user_form"):
            first_name = st.text_input("First Name")
            last_name = st.text_input("Last Name")
            role = st.selectbox("Role", ["user", "expert"])

            submit = st.form_submit_button("Add")
            if submit:
                if all([first_name, last_name, role]):
                    try:
                        email = f"{first_name.lower()}.{last_name.lower()}@system.local"
                        password = "1234"
                        self.cursor.execute("""
                            INSERT INTO users (first_name, last_name, email, password, role)
                            VALUES (?, ?, ?, ?, ?)
                        """, (first_name, last_name, email, password, role))
                        self.conn.commit()
                        st.success(f"User '{first_name} {last_name}' with role '{role}' was added.")
                    except Exception:
                        st.error("User already exists or database error.")
                else:
                    st.warning("Please fill in all fields.")

    def delete_user_form(self):
        st.subheader("Delete user.")
        df = pd.read_sql_query("SELECT id, email FROM users WHERE role != 'admin'", self.conn)
        if df.empty:
            st.info("No users available.")
            return

        user_to_delete = st.selectbox("Choose a user (E-Mail)", df["email"].tolist())

        if st.button("Löschen"):
            self.cursor.execute("DELETE FROM users WHERE email = ?", (user_to_delete,))
            self.conn.commit()
            st.success(f"User '{user_to_delete}' was deleted.")
            st.rerun()

    def show_user_table(self):
        st.subheader("User Overview")
        df = pd.read_sql_query("SELECT id AS ID, first_name, last_name, email, role FROM users", self.conn)
        st.dataframe(df, use_container_width=True)

    def render(self):
        self.set_style()
        self.sidebar()
        st.title("User Management")

        if st.session_state.admin_view == "add":
            self.add_user_form()
        elif st.session_state.admin_view == "delete":
            self.delete_user_form()

        self.show_user_table()

if __name__ == "__main__":
    dashboard = AdminDashboard()
    dashboard.render()
