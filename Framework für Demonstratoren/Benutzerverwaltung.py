import streamlit as st
import pandas as pd
from Datenbank import connect, update_user_role
import Datenbank
from utils import get_full_name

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
            background: linear-gradient(135deg, #52b788, #2d6a4f) !important;
            color: white !important;
            font-weight: bold !important;
            border: none !important;
            border-radius: 15px !important;
            padding: 12px 20px !important;
            margin: 10px 0px !important;
            width: 100% !important;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.3) !important;
            text-transform: uppercase !important;
            letter-spacing: 1px !important;
            font-size: 14px !important;
        }

        section[data-testid="stSidebar"] button:hover {
            background: linear-gradient(135deg, #40916c, #1b4332) !important;
            transform: translateY(-3px) !important;
            box-shadow: 0 6px 15px rgba(0, 0, 0, 0.4) !important;
        }
        
        section[data-testid="stSidebar"] button:active {
            transform: translateY(-1px) !important;
            box-shadow: 0 3px 8px rgba(0, 0, 0, 0.3) !important;
        }

        /* Hauptbereichs-Buttons */
        div.stButton > button {
            background: linear-gradient(135deg, #52b788, #2d6a4f) !important;
            color: white !important;
            font-weight: bold !important;
            border: none !important;
            border-radius: 25px !important;
            padding: 12px 30px !important;
            margin-top: 10px !important;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2) !important;
            text-transform: uppercase !important;
            letter-spacing: 1px !important;
        }

        div.stButton > button:hover {
            background: linear-gradient(135deg, #40916c, #1b4332) !important;
            transform: translateY(-3px) !important;
            box-shadow: 0 8px 15px rgba(0, 0, 0, 0.3) !important;
        }
        
        div.stButton > button:active {
            transform: translateY(-1px) !important;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2) !important;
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
            background: linear-gradient(135deg, #52b788, #2d6a4f) !important;
            border: none !important;
            border-radius: 50% !important;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.3) !important;
            transition: all 0.3s ease !important;
        }

        button[title="Collapse sidebar"]:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 6px 12px rgba(0, 0, 0, 0.4) !important;
        }

        button[title="Collapse sidebar"] svg {
            stroke: white !important;
            fill: white !important;
        }
        
        /* Back Button Style */
        .back-button-container {
            position: absolute;
            top: 20px;
            right: 20px;
            z-index: 1000;
        }
        .back-button-container button {
            background: #52b788 !important;
            color: white !important;
            font-weight: bold !important;
            border: none !important;
            border-radius: 15px !important;
            padding: 10px !important;
            width: 70px !important;
            height: 45px !important;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2) !important;
            font-size: 20px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            text-align: center !important;
        }
        
        .back-button-container button:hover {
            background: linear-gradient(135deg, #40916c, #1b4332) !important;
            transform: translateY(-3px) !important;
            box-shadow: 0 6px 15px rgba(0, 0, 0, 0.4) !important;
        }
        
        .back-button-container button:active {
            transform: translateY(-1px) !important;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2) !important;
        }

        </style>
        """, unsafe_allow_html=True)

    def sidebar(self):
        full_name = get_full_name()
        if full_name:
            st.sidebar.title(f"Welcome {full_name}")
        else:
            st.sidebar.title("Admin menu")
        st.sidebar.write("Navigation")

        if st.sidebar.button("Add user", key="add"):
            st.session_state.admin_view = "add"

        if st.sidebar.button("Delete user", key="delete"):
            st.session_state.admin_view = "delete"

        if st.sidebar.button("Change role", key="change_role_btn"):
            st.session_state.admin_view = "role"

        if st.sidebar.button("Asset Management", key="asset_mgmt"):
            st.session_state.admin_view = "asset"

        st.sidebar.markdown("""<hr style="margin:10px 0;">""", unsafe_allow_html=True)
        
        # Logout-Button mit besserem Stil
        st.sidebar.markdown(
            """
            <style>
            .sidebar-logout-btn {
                background-color: #e63946 !important;
                color: white !important;
                font-weight: bold !important;
                border: none !important;
                border-radius: 15px !important;
                padding: 10px !important;
                width: 100% !important;
                transition: all 0.3s ease !important;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2) !important;
                text-align: center !important;
                margin-top: 10px !important;
            }
            .sidebar-logout-btn:hover {
                background-color: #d00000 !important;
                transform: translateY(-2px) !important;
                box-shadow: 0 6px 15px rgba(0, 0, 0, 0.4) !important;
            }
            </style>
            """,
            unsafe_allow_html=True
        )
        
        if st.sidebar.button("Logout", key="logout", type="primary"):
            self.logout()
            
    def logout(self):
        # Zeige eine schöne Logout-Seite an
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown(
                """
                <div style="text-align: center; padding: 30px; background-color: #f8f9fa; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    <h1 style="color: #2d6a4f;">Logout successful</h1>
                    <p style="font-size: 18px; margin: 20px 0;">You have been logged out successfully.</p>
                    <div style="width: 60px; height: 60px; margin: 20px auto; background-color: #52b788; border-radius: 50%; display: flex; justify-content: center; align-items: center;">
                        <span style="color: white; font-size: 30px;">✓</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
        
        # Zurück zur Login-Seite
        import time
        with st.spinner("You will be redirected to the login page..."):
            time.sleep(1)
            # Alle Session-Variablen löschen, außer "Page"
            for key in list(st.session_state.keys()):
                if key != "Page":
                    del st.session_state[key]
            
            # Zur Login-Seite zurückkehren
            st.session_state["Page"] = "Login"
            st.rerun()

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

        st.markdown(
            f"""
            <style>
                div.stButton > button.delete-button {{
                    background: linear-gradient(135deg, #e63946, #d00000) !important;
                    color: white !important;
                    font-weight: bold !important;
                    border: none !important;
                    border-radius: 25px !important;
                    padding: 12px 30px !important;
                    margin-top: 10px !important;
                    transition: all 0.3s ease !important;
                    box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2) !important;
                    text-transform: uppercase !important;
                    letter-spacing: 1px !important;
                }}
                div.stButton > button.delete-button:hover {{
                    background: linear-gradient(135deg, #d00000, #9d0208) !important;
                    transform: translateY(-3px) !important;
                    box-shadow: 0 8px 15px rgba(0, 0, 0, 0.3) !important;
                }}
                div.stButton > button.delete-button:active {{
                    transform: translateY(-1px) !important;
                    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2) !important;
                }}
            </style>
            """,
            unsafe_allow_html=True,
        )

        if st.button("DELETE", key="delete-btn", type="secondary"):
            self.cursor.execute("DELETE FROM users WHERE email = ?", (user_to_delete,))
            self.conn.commit()
            st.success(f"User '{user_to_delete}' was deleted.")
            st.rerun()

    def show_user_table(self):
        st.subheader("User Overview")
        df = pd.read_sql_query("SELECT id AS ID, first_name, last_name, email, role FROM users", self.conn)
        st.dataframe(df, use_container_width=True)

    def change_role_form(self):
        st.subheader("Change user role")
        df = pd.read_sql_query("SELECT email, role FROM users WHERE role != 'admin'", self.conn)
        if df.empty:
            st.info("No users available.")
            return
        user_email = st.selectbox("Choose user (E-Mail)", df["email"].tolist())
        current_role = df.loc[df["email"] == user_email, "role"].iloc[0]
        new_role = st.selectbox("New role", [r for r in ["user","expert"] if r!=current_role])
        if st.button("Update role", key="update_role"):
            update_user_role(user_email, new_role)
            st.success(f"Role of '{user_email}' updated to '{new_role}'.")
            st.rerun()

    def show_asset_table(self):
        st.subheader("Asset Overview")
        assets = Datenbank.get_all_assets()
        if not assets:
            st.info("No assets available.")
            return

        df = pd.DataFrame(assets, columns=[
            "ID", "Name", "HF_Path", "Type", "Input", "Output", "Profession", "Description"
        ])  # type: ignore

        # Asset-Name als Textfeld eingeben
        asset_to_delete = st.text_input("Enter asset name to delete")
        if st.button("Delete Asset"):
            if asset_to_delete in list(df["Name"]):
                asset_id = list(df[df["Name"] == asset_to_delete]["ID"])[0]
                Datenbank.delete_asset_by_id(asset_id)
                st.success(f"Asset '{asset_to_delete}' was deleted.")
                st.rerun()
            else:
                st.error("Asset not found. Please check the name.")

        st.dataframe(df, use_container_width=True)

    def render(self):
        self.set_style()
        
        # AC Button entfernen
        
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

        if st.session_state.admin_view in ["add", "delete", "role"]:
            self.show_user_table()

if __name__ == "__main__":
    dashboard = AdminDashboard()
    dashboard.render()
