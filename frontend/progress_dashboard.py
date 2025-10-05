import streamlit as st
import requests
import pandas as pd
import plotly.express as px

def show_dashboard(api_url: str, headers: dict):
    st.title("📊 Progress Dashboard")
    st.write("Visualize your consistency and track your journey over time.")

    try:
        resp = requests.get(f"{api_url}/stats/completion", headers=headers)
        if resp.status_code != 200:
            st.error("Could not load progress data.")
            return

        stats = resp.json()
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Challenges", stats['total_challenges'])
        col2.metric("Completed", stats['completed_challenges'])
        col3.metric("Completion Rate", f"{stats['completion_rate']}%")
        
        st.divider()

        if not stats['history']:
            st.info("No challenge history yet. Complete a challenge to see your progress!")
            return

        df = pd.DataFrame(stats['history'])
        df['date'] = pd.to_datetime(df['date'])
        df['completed_val'] = df['completed'].astype(int)

        st.subheader("📈 Completion Rate Over Time")
        df_resampled = df.set_index('date').resample('W').agg(
            completed=('completed_val', 'sum'),
            total=('completed_val', 'size')
        ).reset_index()
        df_resampled['rate'] = (df_resampled['completed'] / df_resampled['total']) * 100
        
        fig_line = px.line(df_resampled, x='date', y='rate', title='Weekly Completion Rate (%)', markers=True)
        fig_line.update_layout(yaxis_title="Completion Rate (%)", xaxis_title="Week")
        st.plotly_chart(fig_line, use_container_width=True)

        st.subheader("🎯 Overall Challenge Status")
        status_counts = df['completed'].value_counts().reset_index()
        status_counts['status'] = status_counts['completed'].map({True: 'Completed', False: 'Pending'})
        
        fig_pie = px.pie(status_counts, values='count', names='status', title='Challenge Completion Breakdown',
                         color='status', color_discrete_map={'Completed':'#28a745', 'Pending':'#dc3545'})
        st.plotly_chart(fig_pie, use_container_width=True)

    except Exception as e:
        st.error(f"An error occurred while building the dashboard: {e}")