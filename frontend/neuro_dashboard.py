import streamlit as st
import requests
import pandas as pd

def show_dashboard(api_url: str, headers: dict):
    st.title("🧠 Neuro-Holistic Care Agent")
    
    language_map = {"English": "English", "हिन्दी (Hindi)": "Hindi", "ಕನ್ನಡ (Kannada)": "Kannada"}
    selected_lang_display = st.selectbox("Select Language", options=list(language_map.keys()))
    selected_lang_code = language_map[selected_lang_display]

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🩺 Real-Time Patient State")
        try:
            resp = requests.get(f"{api_url}/neuro/state", headers=headers)
            state = resp.json().get("state","Unknown") if resp.status_code==200 else "Error"
            color_map = {"Calm": "#28a745", "Anxious": "#dc3545", "Fatigued": "#ffc107", "Tired": "#ffc107", "Frustrated": "#6f42c1"}
            color = color_map.get(state, "#6c757d")
            st.markdown(f"""
                <div style='background-color: {color}; padding: 20px; border-radius: 10px; text-align: center;'>
                    <h3 style='color: white; margin: 0;'>{state}</h3>
                </div>
            """, unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Error fetching state: {e}")

    with col2:
        st.subheader("🌍 Context-Aware Translator")
        intent = st.text_input("Enter patient's simple intent:", value="I need water")
        if st.button("Translate Intent"):
            if intent:
                try:
                    url = f"{api_url}/neuro/translate?language={selected_lang_code}"
                    resp = requests.post(url, headers=headers, json={"state":state,"intent":intent})
                    if resp.status_code==200:
                        st.success(f"**Generated Message:** {resp.json().get('generated_message','')}")
                    else:
                        st.error(f"Translation failed: {resp.text}")
                except Exception as e: st.error(f"Error: {e}")

    st.divider()
    st.subheader("🖼️ Pictographic Communication Board")
    st.write("Click an icon to communicate a basic need.")
    
    icons = { "I am hungry": "🍔", "I am thirsty": "💧", "I am in pain": "💔", "I feel sleepy": "😴" }
    
    cols = st.columns(len(icons))
    for i, (intent_text, icon) in enumerate(icons.items()):
        if cols[i].button(icon, use_container_width=True, help=intent_text):
            with st.spinner("Translating..."):
                url = f"{api_url}/neuro/translate?language={selected_lang_code}"
                resp = requests.post(url, headers=headers, json={"state": state, "intent": intent_text})
                if resp.status_code == 200:
                    st.success(f"**Caregiver Message:** {resp.json().get('generated_message','')}")
                else:
                    st.error("Translation failed.")

    st.divider()
    st.subheader("🗣️ Speech Emotion & Intent Fusion")
    uploaded_file = st.file_uploader("Upload patient audio (.wav, .mp3)", type=["wav", "mp3"])

    if uploaded_file is not None:
        if st.button("Analyze Speech"):
            with st.spinner("Analyzing audio... This may take a moment."):
                files = {'file': (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                try:
                    resp = requests.post(f"{api_url}/neuro/fuse_speech", headers=headers, files=files)
                    if resp.status_code == 200:
                        data = resp.json()
                        st.success("Analysis Complete!")
                        st.write(f"**Detected Intent (from speech):** `{data['transcribed_intent']}`")
                        st.write(f"**Detected Emotion (from tone):** `{data['detected_emotion']}`")
                        st.info(f"**AI Generated Message:** {data['fused_message']}")
                    else:
                        st.error(f"Analysis failed: {resp.json().get('detail', 'Unknown error')}")
                except requests.exceptions.RequestException as e:
                    st.error(f"Connection error: {e}")

    st.divider()
    st.subheader("📋 Recent Activity Log")
    try:
        resp = requests.get(f"{api_url}/neuro/logs", headers=headers)
        if resp.status_code==200 and resp.json():
            df = pd.DataFrame(resp.json())
            df['timestamp'] = pd.to_datetime(df['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
            st.dataframe(df[['timestamp','state','intent','generated_message']], use_container_width=True)
        else:
            st.info("No logs have been recorded yet.")
    except Exception as e:
        st.error(f"Error loading logs: {e}")