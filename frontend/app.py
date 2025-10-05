import streamlit as st
import requests
import pandas as pd
from datetime import datetime
from calendar import month_name

import habit_dashboard
import neuro_dashboard
import progress_dashboard
import careplan_dashboard

API_URL = "http://127.0.0.1:8000"
st.set_page_config(page_title="AI Health Hub", layout="wide", page_icon="🧠")

def refresh_app():
    st.rerun()

def get_calendar_df(data):
    if not data:
        return pd.DataFrame()
    df = pd.DataFrame(data)
    df['date'] = pd.to_datetime(df['date'])
    return df

def render_calendar(df, year, month):
    st.subheader(f"{month_name[month]} {year}")
    
    first_day = datetime(year, month, 1)
    start_day_weekday = first_day.weekday() 
    
    days_of_week = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    cols = st.columns(7)
    for i, day_name in enumerate(days_of_week):
        cols[i].markdown(f"<p style='text-align: center; font-weight: bold;'>{day_name}</p>", unsafe_allow_html=True)

    for _ in range(start_day_weekday):
        cols[_].empty()
        
    days_in_month = pd.Period(f'{year}-{month}').days_in_month
    
    current_col_index = start_day_weekday
    for day in range(1, days_in_month + 1):
        with cols[current_col_index % 7]:
            date_obj = datetime(year, month, day).date()
            day_data = df[df['date'].dt.date == date_obj]
            
            style = "border: 1px solid #444; border-radius: 5px; padding: 5px; text-align: center; height: 80px;"
            if not day_data.empty and day_data.iloc[0]['completed']:
                style += "background-color: #28a745;"
            elif not day_data.empty:
                 style += "background-color: #dc3545;"
            
            st.markdown(f"<div style='{style}'>{day}</div>", unsafe_allow_html=True)
        current_col_index += 1

def login_user(username, password):
    try:
        resp = requests.post(f"{API_URL}/auth/login", data={"username": username, "password": password})
        if resp.status_code == 200:
            st.session_state.token = resp.json()["access_token"]
            st.session_state.username = username
            refresh_app()
        else:
            st.error(f"Login failed: {resp.json().get('detail', 'Unknown error')}")
    except requests.exceptions.RequestException:
        st.error("Connection error: Cannot reach backend.")

def signup_user(username, password):
    try:
        resp = requests.post(f"{API_URL}/auth/signup", json={"username": username, "password": password})
        if resp.status_code == 200:
            st.success("Signup successful! Please log in.")
        else:
            st.error(f"Signup failed: {resp.json().get('detail','Unknown error')}")
    except requests.exceptions.RequestException:
        st.error("Connection error: Cannot reach backend.")

if "token" not in st.session_state:
    st.title("🔮 Welcome to AI Health Hub")
    auth_tab1, auth_tab2 = st.tabs(["🔑 Login", "🆕 Sign Up"])
    with auth_tab1:
        with st.form("login_form"):
            username = st.text_input("👤 Username")
            password = st.text_input("🔒 Password", type="password")
            if st.form_submit_button("Login"): login_user(username, password)
    with auth_tab2:
        with st.form("signup_form"):
            new_username = st.text_input("👤 Choose username")
            new_password = st.text_input("🔒 Choose password", type="password")
            if st.form_submit_button("Sign Up"): signup_user(new_username, new_password)
else:
    headers = {"Authorization": f"Bearer {st.session_state.token}"}
    
    with st.sidebar:
        st.title(f"👋 Hi, {st.session_state.username}!")
        page = st.radio("Choose dashboard", 
                        ("🌱 Habit Builder", "🧠 Neuro Care", "📝 Care Plan", "📊 Progress"))
        st.divider()

        st.subheader("🎯 Today's Challenge")
        try:
            resp = requests.get(f"{API_URL}/challenge/today", headers=headers)
            if resp.status_code == 200:
                challenge = resp.json()
                status = "✅ Completed" if challenge['completed'] else "❌ Pending"
                st.markdown(f"**{challenge['description']}**\n\n_Status: {status}_")
                if not challenge['completed']:
                    if st.button("Mark as Completed"):
                        requests.post(f"{API_URL}/challenge/complete/{challenge['id']}", headers=headers)
                        refresh_app()
            else: st.info("No challenge for today.")
        except Exception: st.error("Failed to load today's challenge.")
        
        st.divider()

        try:
            resp = requests.get(f"{API_URL}/challenge/calendar", headers=headers)
            calendar_data = resp.json() if resp.status_code == 200 else []
            calendar_df = get_calendar_df(calendar_data)
            
            today = datetime.today()
            render_calendar(calendar_df, today.year, today.month)
        except Exception as e:
            st.error(f"Error loading calendar: {e}")

        st.divider()
        if st.button("🚪 Logout"):
            del st.session_state.token
            del st.session_state.username
            refresh_app()

    if page == "🌱 Habit Builder":
        habit_dashboard.show_dashboard(api_url=API_URL, headers=headers)
    elif page == "🧠 Neuro Care":
        neuro_dashboard.show_dashboard(api_url=API_URL, headers=headers)
    elif page == "📝 Care Plan":
        careplan_dashboard.show_dashboard(api_url=API_URL, headers=headers)
    elif page == "📊 Progress":
        progress_dashboard.show_dashboard(api_url=API_URL, headers=headers)