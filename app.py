import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# Page Configuration
st.set_page_config(
    page_title="CogniStream AI Analytics",
    page_icon="🧠",
    layout="wide"
)

# Custom CSS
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

# Header
st.title("🧠 CogniStream")
st.subheader("AI Cognitive Load Monitoring & Analytics")

# Sidebar Navigation
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "Live Simulation",
        "Cognitive Analysis",
        "Pattern Insights",
        "Decision Assistant",
        "Dataset Analysis"
    ]
)

# 1. Dashboard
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

# 2. Live Simulation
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

# 3. Cognitive Analysis
elif page == "Cognitive Analysis":

    st.header("Cognitive Load Analysis")

    load = st.slider("Enter Cognitive Load", 0, 100, 50)

    st.progress(load)

    st.write(f"Current Cognitive Load: {load}%")

    if load < 40:
        st.success("Low Cognitive Load")
    elif load < 75:
        st.warning("Moderate Cognitive Load")
    else:
        st.error("High Cognitive Load")

# 4. Pattern Insights
elif page == "Pattern Insights":

    st.header("Pattern Insights")

    st.info("Explore cognitive performance patterns and trends.")

    pattern_data = pd.DataFrame({
        "Session": range(1, 11),
        "Load": np.random.randint(30, 100, 10)
    })

    fig = px.bar(
        pattern_data,
        x="Session",
        y="Load",
        title="Cognitive Load Patterns",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

# 5. Decision Assistant
elif page == "Decision Assistant":

    st.header("AI Decision Assistant")

    st.write("Cognitive Performance Recommendations")

    user_load = st.slider(
        "Select Current Cognitive Load",
        0, 100, 50
    )

    if user_load >= 75:
        st.warning("High load detected. Consider taking a break.")
    elif user_load >= 40:
        st.info("Moderate load. Maintain a balanced work pace.")
    else:
        st.success("Low load. You can continue your activities.")

# 6. Dataset Analysis
elif page == "Dataset Analysis":

    st.header("📊 Real Data Analysis")
    st.write("Upload your CSV dataset for analysis.")

    uploaded_file = st.file_uploader(
        "Upload CSV File",
        type=["csv"]
    )

    if uploaded_file is not None:

        try:
            df = pd.read_csv(uploaded_file)

            if df.empty:
                st.warning("The uploaded dataset is empty.")

            else:
                st.success("Dataset uploaded successfully!")

                # Dataset Preview
                st.subheader("Dataset Preview")
                st.dataframe(
                    df.head(10),
                    use_container_width=True
                )

                # Dataset Overview
                st.subheader("Dataset Overview")

                col1, col2, col3 = st.columns(3)

                col1.metric("Total Rows", df.shape[0])
                col2.metric("Total Columns", df.shape[1])
                col3.metric(
                    "Missing Values",
                    int(df.isnull().sum().sum())
                )

                # Missing Values
                st.subheader("Missing Values Analysis")

                missing = df.isnull().sum().reset_index()
                missing.columns = ["Column", "Missing Values"]

                st.dataframe(
                    missing,
                    use_container_width=True
                )

                # Statistical Summary
                st.subheader("Statistical Summary")

                st.dataframe(
                    df.describe(include="all").transpose(),
                    use_container_width=True
                )

                # Numeric Data Analysis
                numeric_df = df.select_dtypes(
                    include="number"
                )

                if not numeric_df.empty:

                    st.subheader("Data Visualization")

                    selected_column = st.selectbox(
                        "Select Numeric Column",
                        numeric_df.columns
                    )

                    fig = px.histogram(
                        df,
                        x=selected_column,
                        title=f"Distribution of {selected_column}",
                        template="plotly_dark"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                    # Correlation Analysis
                    st.subheader("Correlation Analysis")

                    if numeric_df.shape[1] >= 2:

                        corr = numeric_df.corr()

                        fig2 = px.imshow(
                            corr,
                            text_auto=True,
                            title="Correlation Heatmap",
                            template="plotly_dark"
                        )

                        st.plotly_chart(
                            fig2,
                            use_container_width=True
                        )

                    else:
                        st.info(
                            "At least two numeric columns are required "
                            "for correlation analysis."
                        )

                else:
                    st.info("No numeric columns found in dataset.")

                # Download Dataset
                csv = df.to_csv(index=False).encode("utf-8")

                st.download_button(
                    "Download Dataset",
                    data=csv,
                    file_name="analyzed_dataset.csv",
                    mime="text/csv"
                )

        except Exception as e:
            st.error(f"Unable to process CSV: {e}")