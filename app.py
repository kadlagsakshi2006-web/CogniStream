import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="CogniStream AI Analytics",
    page_icon="🧠",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #101827;
    color: white;
}
[data-testid="stMetric"] {
    background-color: #1d293b;
    padding: 20px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

st.title("🧠 CogniStream")
st.subheader("AI Cognitive Load Monitoring & Analytics")

st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Select Module",
    ["Dashboard", "Live Simulation",
     "Cognitive Analysis", "Pattern Insights",
     "Decision Assistant"]
)

if page == "Dashboard":

    st.header("Executive Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Sessions", "1,250")
    col2.metric("Average Load", "68%")
    col3.metric("High Load Cases", "245")
    col4.metric("System Status", "Active")

    data = pd.DataFrame({
        "Time": range(1, 11),
        "Cognitive Load": np.random.randint(30, 100, 10),
        "Focus Level": np.random.randint(40, 100, 10)
    })

    fig = px.line(
        data,
        x="Time",
        y=["Cognitive Load", "Focus Level"],
        title="Cognitive Performance Trends",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Cognitive Load Distribution")

    fig2 = px.pie(
        names=["Low", "Medium", "High"],
        values=[35, 40, 25],
        hole=0.5,
        template="plotly_dark"
    )

    st.plotly_chart(fig2, use_container_width=True)

elif page == "Live Simulation":

    st.header("Live Cognitive Load Simulation")

    load = st.slider("Cognitive Load", 0, 100, 65)

    st.metric("Current Load", f"{load}%")

    if load < 40:
        st.success("Low Cognitive Load")
    elif load < 75:
        st.warning("Moderate Cognitive Load")
    else:
        st.error("High Cognitive Load")

elif page == "Cognitive Analysis":

    st.header("Cognitive Load Analysis")

    load = st.slider("Enter Cognitive Load", 0, 100, 50)

    st.progress(load)

    st.write(f"Current Cognitive Load: {load}%")

elif page == "Pattern Insights":

    st.header("Pattern Insights")

    st.info("Explore cognitive performance patterns and trends.")

elif page == "Decision Assistant":

    st.header("AI Decision Assistant")

    st.write("Cognitive Performance Recommendations")

    st.success("Take regular breaks and maintain focus.")