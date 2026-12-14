import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(
    page_title="CogniStream",
    page_icon="🧠",
    layout="wide"
)

# Dark Theme CSS
st.markdown("""
<style>
.stApp {
    background-color: #080D19;
    color: #E5E7EB;
}
[data-testid="stSidebar"] {
    background-color: #050914;
}
.metric-card {
    background: #111827;
    border: 1px solid #263449;
    padding: 20px;
    border-radius: 12px;
}
.metric-value {
    font-size: 30px;
    font-weight: bold;
    color: #2DD4BF;
}
.metric-label {
    color: #9CA3AF;
    font-size: 14px;
}
h1, h2, h3 {
    color: #F8FAFC;
}
</style>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.title("🧠 CogniStream")
st.sidebar.caption("Cognitive Intelligence Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Live Simulation",
        "Cognitive Load",
        "Knowledge Graph",
        "Decision Assistant",
        "Pattern Insights",
        "Settings"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("COGNITIVE ANALYTICS V1.0")

# Sample simulated data
np.random.seed(42)

df = pd.DataFrame({
    "Hour": range(1, 13),
    "Focus": np.random.randint(45, 95, 12),
    "Workload": np.random.randint(30, 90, 12),
    "Stress": np.random.randint(20, 80, 12)
})

if page == "Dashboard":

    st.title("CogniStream Dashboard")
    st.caption("Cognitive Load Monitoring & Analytics Platform")

    st.markdown("---")

    # KPI Cards
    c1, c2, c3, c4 = st.columns(4)

    cards = [
        ("Cognitive Load", "62%", "Moderate"),
        ("Focus Score", "78%", "Good"),
        ("Stress Level", "35%", "Low"),
        ("Alertness", "85%", "Optimal")
    ]

    for col, (label, value, status) in zip(
        [c1, c2, c3, c4], cards
    ):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
                <div class="metric-label">{status}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("## Cognitive Load Overview")

    left, right = st.columns(2)

    with left:
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=62,
            title={"text": "Cognitive Load"},
            number={"suffix": "%"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#2DD4BF"},
                "bgcolor": "#111827",
                "steps": [
                    {"range": [0, 40], "color": "#163B3B"},
                    {"range": [40, 70], "color": "#164E63"},
                    {"range": [70, 100], "color": "#542B3A"}
                ]
            }
        ))
        fig.update_layout(
            paper_bgcolor="#111827",
            font_color="white",
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("### Burnout Risk Analytics")
        st.progress(0.45)
        st.caption("Daily Accumulation: 45%")

        st.progress(0.22)
        st.caption("Weekly Trend: 22%")

        st.progress(0.14)
        st.caption("Burnout Risk Indicator: 14%")

        st.info(
            "Sample Insight: Workload is moderate. "
            "Consider regular breaks."
        )

    st.markdown("## Focus History (Last 12 Hours)")

    chart = px.bar(
        df,
        x="Hour",
        y="Focus",
        color="Focus",
        color_continuous_scale=["#164E63", "#2DD4BF"]
    )

    chart.update_layout(
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="white",
        height=350,
        coloraxis_showscale=False,
        xaxis_title="Hour",
        yaxis_title="Focus Score"
    )

    st.plotly_chart(chart, use_container_width=True)

    st.markdown("## Workload Analysis")

    chart2 = px.line(
        df,
        x="Hour",
        y=["Focus", "Workload", "Stress"],
        markers=True
    )

    chart2.update_layout(
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="white",
        height=350
    )

    st.plotly_chart(chart2, use_container_width=True)

elif page == "Live Simulation":

    st.title("Live Simulation")
    st.caption("Simulated cognitive monitoring")

    load = st.slider("Cognitive Load", 0, 100, 62)
    focus = st.slider("Focus Level", 0, 100, 78)
    stress = st.slider("Stress Level", 0, 100, 35)

    st.metric("Current Load", f"{load}%")
    st.metric("Current Focus", f"{focus}%")
    st.metric("Current Stress", f"{stress}%")

    st.info("These are simulated values, not live biometric readings.")

elif page == "Cognitive Load":

    st.title("Cognitive Load Analysis")
    st.write("Analyze workload, focus and stress patterns.")
    st.dataframe(df, use_container_width=True)

elif page == "Knowledge Graph":

    st.title("Knowledge Graph")
    st.write("Explore relationships between cognitive metrics.")
    corr = df[["Focus", "Workload", "Stress"]].corr()
    st.dataframe(corr, use_container_width=True)

elif page == "Decision Assistant":

    st.title("Decision Assistant")
    st.write("Sample data-based recommendations.")
    st.success("Maintain regular breaks and monitor workload.")

elif page == "Pattern Insights":

    st.title("Pattern Insights")
    st.write("Explore trends and patterns in cognitive metrics.")
    st.line_chart(df.set_index("Hour"))

elif page == "Settings":

    st.title("Settings")
    st.write("CogniStream Dashboard Configuration")
    st.caption("Version 1.0")

st.sidebar.markdown("---")
st.sidebar.caption("Demo Mode | Sample Data")