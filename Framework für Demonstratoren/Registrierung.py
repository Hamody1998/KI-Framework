import streamlit as st
from Datenbank import create_user_table, add_user, user_exists

class RegistrierungSeite:
    def __init__(self):
        self.first_name = ""
        self.last_name = ""
        self.email = ""
        self.password = ""
        self.confirm_password = ""

    def render(self):
        create_user_table()

        st.markdown("""
            <style>
            .stApp {
                background-color: #e8f5e9;
            }
            h2 {
                color: #338022;
                text-align: center;
                margin-bottom: 1.5rem;
            }
            .stButton > button {
                background: linear-gradient(135deg, #52b788, #2d6a4f) !important;
                color: white !important;
                font-weight: bold !important;
                border: none !important;
                border-radius: 12px !important;
                padding: 10px 25px !important;
                transition: all 0.3s ease !important;
                box-shadow: 0 4px 8px rgba(0,0,0,0.15) !important;
            }
            .stButton > button:hover {
                background: linear-gradient(135deg, #40916c, #1b4332) !important;
                transform: translateY(-2px) !important;
            }
            .stButton > button:active {
                transform: translateY(0) !important;
            }
            .stTextInput > div > div > input {
                border-radius: 8px;
                border: 1px solid #ccc;
                padding: 8px 10px;
            }
            </style>
        """, unsafe_allow_html=True)

        st.markdown("<h2>Registration</h2>", unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            self.first_name = st.text_input("First name")
            self.last_name = st.text_input("Last name")
            self.email = st.text_input("E-Mail")
            self.password = st.text_input("Password", type="password")
            self.confirm_password = st.text_input("Confirm Password", type="password")

            if st.button("Create"):
                self.handle_submit()

    def handle_submit(self):
        self.first_name = self.first_name.strip()
        self.last_name = self.last_name.strip()
        self.email = self.email.strip()
        self.password = self.password.strip()
        self.confirm_password = self.confirm_password.strip()

        if not all([self.first_name, self.last_name, self.email, self.password, self.confirm_password]):
            st.error("Please fill in all fields.")
        elif self.password != self.confirm_password:
            st.error("Passwords do not match.")
        elif user_exists(self.email):
            st.error("This email is already registered.")
        else:
            add_user(self.first_name, self.last_name, self.email, self.password, "user")
            st.success(f" User {self.first_name} was successfully registered!")
