import streamlit as st
import requests

def show_dashboard(api_url: str, headers: dict):
    st.title("🌱 Health Habit Builder")
    st.write("Your personal space to track streaks, chat with your AI coach, and manage your habits.")

    col1, col2 = st.columns(2)
    try:
        resp = requests.get(f"{api_url}/habit/streaks", headers=headers)
        if resp.status_code == 200:
            streaks = resp.json()
            col1.metric("🔥 Current Streak", f"{streaks.get('current_streak', 0)} days")
            col2.metric("🏆 Longest Streak", f"{streaks.get('longest_streak', 0)} days")
        else: st.error(f"Failed to load streaks: {resp.text}")
    except Exception as e: st.error(f"Error fetching streaks: {e}")
    st.divider()

    st.subheader("💡 Your Custom Habits")
    st.write("Add habits you want to focus on. The AI will use these to generate personalized daily challenges.")
    
    try:
        resp_habits = requests.get(f"{api_url}/habits", headers=headers)
        custom_habits = resp_habits.json() if resp_habits.status_code == 200 else []

        for habit in custom_habits:
            h_col1, h_col2 = st.columns([0.9, 0.1])
            h_col1.info(habit['description'])
            if h_col2.button("🗑️", key=f"del_{habit['id']}"):
                requests.delete(f"{api_url}/habits/{habit['id']}", headers=headers)
                st.rerun()

        with st.form("new_habit_form", clear_on_submit=True):
            new_habit_desc = st.text_input("Enter a new habit:", placeholder="e.g., Meditate for 10 minutes")
            if st.form_submit_button("Add Habit"):
                if new_habit_desc:
                    requests.post(f"{api_url}/habits", headers=headers, json={"description": new_habit_desc})
                    st.rerun()
    except Exception as e:
        st.error(f"Could not load custom habits: {e}")
    
    st.divider()

    st.subheader("💬 Chat with AI Habit Coach")
    if "messages" not in st.session_state:
        st.session_state.messages = [{"role":"assistant","content":"👋 Hello! How can I help you build a new habit today?"}]

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Ask for advice or motivation..."):
        st.session_state.messages.append({"role":"user","content":prompt})
        with st.chat_message("user"): st.markdown(prompt)
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            try:
                resp = requests.post(f"{api_url}/habit/coach", headers=headers, json={"message":prompt})
                reply = resp.json().get("response","I'm not sure how to respond to that.") if resp.status_code==200 else f"⚠️ Error: {resp.text}"
            except Exception as e: reply = f"⚠️ Connection error: {e}"
            message_placeholder.markdown(reply)
            st.session_state.messages.append({"role":"assistant","content":reply})