import streamlit as st
import requests

def show_dashboard(api_url: str, headers: dict):
    st.title("📝 Daily Care Plan")
    st.write("View the patient's daily schedule and get AI-powered suggestions to adapt the plan based on their real-time state.")

    try:
        resp = requests.get(f"{api_url}/careplan", headers=headers)
        if resp.status_code != 200:
            st.error("Could not load the care plan.")
            return

        plan = resp.json()
        st.subheader(plan.get('description', 'Care Plan'))

        for activity in plan.get('activities', []):
            st.markdown(f"**{activity['time']}**: {activity['description']}")
            
            with st.expander("Get AI Suggestion for this activity"):
                if st.button("Analyze & Suggest", key=f"btn_{activity['id']}"):
                    with st.spinner("Getting patient state and generating suggestion..."):
                        state_resp = requests.get(f"{api_url}/neuro/state", headers=headers)
                        if state_resp.status_code != 200:
                            st.error("Could not determine patient's current state.")
                            st.stop()
                        
                        current_state = state_resp.json().get("state", "Unknown")
                        st.write(f"Patient's current state is: **{current_state}**")

                        tweak_req = {
                            "activity_description": activity['description'],
                            "current_state": current_state
                        }
                        tweak_resp = requests.post(f"{api_url}/careplan/suggest_tweak", headers=headers, json=tweak_req)
                        
                        if tweak_resp.status_code == 200:
                            suggestion = tweak_resp.json()
                            st.info(f"**Suggestion:** {suggestion['suggestion']}")
                            st.caption(f"**Reason:** {suggestion['reason']}")
                        else:
                            st.error("Could not generate a suggestion.")

            st.markdown("---")

    except requests.exceptions.RequestException as e:
        st.error(f"Connection Error: Could not reach the server. {e}")