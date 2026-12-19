"""CogniStream: an interactive cognitive-load analytics demo."""

from __future__ import annotations

import csv
import io
import re

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="CogniStream | Cognitive Analytics",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

BG = "#0b1020"
PANEL = "#111a2e"
GRID = "#25334a"
TEXT = "#e6edf7"
MUTED = "#9aabc2"
TEAL = "#49d6c5"
BLUE = "#729bff"
AMBER = "#ffbf69"
PLOT_CONFIG = {"displaylogo": False, "scrollZoom": True}

st.markdown(
    f"""
    <style>
    :root {{ color-scheme: dark; }}
    .stApp {{ background: {BG}; color: {TEXT}; }}
    [data-testid="stHeader"] {{ background: rgba(11,16,32,.86); }}
    [data-testid="stSidebar"] {{ background: #080d19; border-right: 1px solid {GRID}; }}
    [data-testid="stSidebar"] * {{ color: {TEXT}; }}
    [data-testid="stMetric"] {{ background: {PANEL}; border: 1px solid {GRID};
        padding: 16px 18px; border-radius: 14px; }}
    [data-testid="stMetricLabel"] {{ color: {MUTED}; }}
    [data-testid="stMetricValue"] {{ color: {TEXT}; }}
    .hero {{ padding: 24px 28px; border: 1px solid {GRID}; border-radius: 18px;
        background: linear-gradient(120deg, #14243b, #101729 62%, #102b35); margin-bottom: 18px; }}
    .eyebrow {{ color: {TEAL}; text-transform: uppercase; letter-spacing: .13em;
        font-size: .76rem; font-weight: 700; }}
    .hero h1 {{ color: {TEXT}; margin: 5px 0 3px; }}
    .hero p {{ color: {MUTED}; margin: 0; }}
    h1, h2, h3 {{ color: {TEXT}; }}
    div[data-testid="stAlert"] {{ border-radius: 12px; }}
    .block-container {{ padding-top: 2rem; padding-bottom: 3rem; }}
    </style>
    """,
    unsafe_allow_html=True,
)


def make_demo_data() -> pd.DataFrame:
    """Return reproducible, explicitly synthetic hourly example data."""
    rng = np.random.default_rng(42)
    hours = pd.date_range(end=pd.Timestamp.now().floor("h"), periods=24, freq="h")
    baseline = 54 + 12 * np.sin(np.linspace(-1.1, 2.8, len(hours)))
    load = np.clip(baseline + rng.normal(0, 8, len(hours)), 15, 96).round()
    focus = np.clip(91 - load * 0.38 + rng.normal(0, 7, len(hours)), 20, 98).round()
    stress = np.clip(18 + load * 0.57 + rng.normal(0, 8, len(hours)), 5, 96).round()
    return pd.DataFrame(
        {"Timestamp": hours, "Cognitive Load": load, "Focus Level": focus, "Stress Level": stress}
    )


def style_chart(fig, height: int = 390):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font={"color": TEXT, "family": "Inter, sans-serif"},
        height=height,
        margin={"l": 20, "r": 20, "t": 58, "b": 20},
        legend={"orientation": "h", "y": 1.12, "x": 0},
        hoverlabel={"bgcolor": "#18243a", "font_color": TEXT},
    )
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID)
    return fig


def find_metric_column(frame: pd.DataFrame, aliases: tuple[str, ...]) -> str | None:
    normalized = {
        re.sub(r"[^a-z0-9]+", "", str(column).lower()): str(column)
        for column in frame.select_dtypes(include="number").columns
    }
    for alias in aliases:
        key = re.sub(r"[^a-z0-9]+", "", alias.lower())
        if key in normalized:
            return normalized[key]
    return None


def csv_validation(raw: bytes) -> tuple[pd.DataFrame | None, list[str], list[str]]:
    """Parse a CSV and return the frame, blocking errors, and non-blocking notes."""
    errors: list[str] = []
    notes: list[str] = []
    if not raw:
        return None, ["The selected file is empty."], notes
    if len(raw) > 10 * 1024 * 1024:
        return None, ["Files must be 10 MB or smaller."], notes
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None, ["The file must use UTF-8 or UTF-8 with BOM encoding."], notes
    try:
        header = next(csv.reader(io.StringIO(text)))
    except (csv.Error, StopIteration):
        return None, ["The file does not contain a readable CSV header."], notes
    stripped = [name.strip() for name in header]
    if not stripped or all(not name for name in stripped):
        errors.append("Add a header row with at least one named column.")
    if any(not name for name in stripped):
        errors.append("Every column needs a non-empty name.")
    duplicates = sorted({name for name in stripped if name and stripped.count(name) > 1})
    if duplicates:
        errors.append("Column names must be unique: " + ", ".join(duplicates[:8]))
    if errors:
        return None, errors, notes
    try:
        frame = pd.read_csv(io.StringIO(text), encoding="utf-8-sig")
    except (pd.errors.ParserError, pd.errors.EmptyDataError, ValueError) as exc:
        return None, [f"Could not parse this CSV: {exc}"], notes
    if frame.empty:
        return None, ["The CSV has column names but no data rows."], notes
    frame.columns = [str(column).strip() for column in frame.columns]
    blank_columns = [column for column in frame if not column or column.lower().startswith("unnamed:")]
    if blank_columns:
        return None, ["Remove blank or unnamed columns before uploading."], notes
    if frame.dropna(how="all").empty:
        return None, ["The CSV contains no rows with data."], notes
    if frame.columns.duplicated().any():
        return None, ["Column names must be unique."], notes
    for column in frame.columns:
        if re.search(r"date|time|timestamp", str(column), flags=re.IGNORECASE):
            parsed = pd.to_datetime(frame[column], errors="coerce")
            if parsed.notna().mean() >= 0.8:
                frame[column] = parsed
    missing = int(frame.isna().sum().sum())
    if missing:
        notes.append(f"Found {missing:,} missing cells. Charts omit missing values for the selected fields.")
    numeric = frame.select_dtypes(include="number").columns
    if len(numeric) == 0:
        notes.append("No numeric columns were detected; summary and numeric charts will be limited.")
    else:
        out_of_range = [
            str(column)
            for column in numeric
            if frame[column].dropna().size
            and ((frame[column].dropna() < 0) | (frame[column].dropna() > 100)).any()
        ]
        if out_of_range:
            notes.append(
                "Values outside 0–100 appear in " + ", ".join(out_of_range[:5])
                + ". Confirm units before interpreting these as percentages."
            )
    return frame, errors, notes


def get_time_column(frame: pd.DataFrame) -> str | None:
    for column in frame.columns:
        if pd.api.types.is_datetime64_any_dtype(frame[column]):
            return str(column)
    return None


def metric_stat(frame: pd.DataFrame, aliases: tuple[str, ...]) -> tuple[str, str] | None:
    column = find_metric_column(frame, aliases)
    if column is None:
        return None
    value = frame[column].dropna()
    if value.empty:
        return None
    return column, f"{value.mean():.1f}"


def page_header(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="hero"><div class="eyebrow">CogniStream analytics</div>'
        f"<h1>{title}</h1><p>{subtitle}</p></div>",
        unsafe_allow_html=True,
    )


demo = make_demo_data()
if "cognitive_dataset" not in st.session_state:
    st.session_state["cognitive_dataset"] = None
uploaded_data = st.session_state["cognitive_dataset"]
active_data = uploaded_data if isinstance(uploaded_data, pd.DataFrame) else demo
data_label = "Uploaded dataset" if uploaded_data is not None else "Synthetic demo data"

st.sidebar.markdown("## 🧠 CogniStream")
st.sidebar.caption("Cognitive load monitoring & analytics")
page = st.sidebar.radio(
    "Navigate",
    ["Dashboard", "Live Simulation", "Cognitive Analysis", "Pattern Insights", "Decision Assistant", "Dataset Analysis"],
    label_visibility="collapsed",
)
st.sidebar.divider()
st.sidebar.caption(f"DATA SOURCE · {data_label.upper()}")
if uploaded_data is not None and st.sidebar.button("Clear uploaded dataset", width="stretch"):
    st.session_state["cognitive_dataset"] = None
    st.rerun()
st.sidebar.caption("Demo insights are descriptive examples, not clinical assessments.")


if page == "Dashboard":
    page_header("Cognitive overview", "A clear view of workload, focus and stress signals.")
    st.caption(f"Current view: {data_label}. Synthetic values are shown until a CSV is uploaded.")
    load_stat = metric_stat(active_data, ("cognitive load", "load", "workload"))
    focus_stat = metric_stat(active_data, ("focus", "focus level", "focus score"))
    stress_stat = metric_stat(active_data, ("stress", "stress level", "stress score"))
    cols = st.columns(4)
    cols[0].metric("Records", f"{len(active_data):,}")
    cols[1].metric(load_stat[0] if load_stat else "Numeric fields", load_stat[1] if load_stat else str(len(active_data.select_dtypes(include="number").columns)))
    cols[2].metric(focus_stat[0] if focus_stat else "Missing cells", focus_stat[1] if focus_stat else f"{int(active_data.isna().sum().sum()):,}")
    cols[3].metric(stress_stat[0] if stress_stat else "Data source", stress_stat[1] if stress_stat else ("CSV" if uploaded_data is not None else "Demo"))
    if not any((load_stat, focus_stat, stress_stat)) and uploaded_data is not None:
        st.info("This CSV has no recognizable cognitive metric columns. Use Cognitive Analysis to explore its numeric fields.")

    numeric = active_data.select_dtypes(include="number")
    if numeric.empty:
        st.warning("No numeric fields are available to chart. Upload a dataset with numeric measurements.")
    else:
        left, right = st.columns([1.65, 1])
        time_col = get_time_column(active_data)
        with left:
            chart_frame = active_data.copy()
            chart_frame["Record"] = np.arange(1, len(chart_frame) + 1)
            x_col = time_col or "Record"
            metrics = [column for column in [load_stat, focus_stat, stress_stat] if column]
            selected = [item[0] for item in metrics] or list(numeric.columns[:3])
            fig = px.line(chart_frame, x=x_col, y=selected, markers=True, title="Cognitive signals over time" if time_col else "Cognitive signals by record")
            fig.update_traces(line={"width": 2.5})
            style_chart(fig)
            st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)
        with right:
            if load_stat:
                values = active_data[load_stat[0]].dropna()
                counts = pd.cut(values, bins=[-np.inf, 40, 70, np.inf], labels=["Lower", "Moderate", "Higher"], include_lowest=True).value_counts().reindex(["Lower", "Moderate", "Higher"], fill_value=0)
                fig = px.pie(names=counts.index, values=counts.values, hole=.68, title=f"{load_stat[0]} distribution", color=counts.index, color_discrete_map={"Lower": TEAL, "Moderate": BLUE, "Higher": AMBER})
                fig.update_traces(textinfo="label+percent", hovertemplate="%{label}<br>%{value} records<extra></extra>")
            else:
                counts = active_data[numeric.columns[0]].dropna()
                fig = px.histogram(counts, x=counts.name, nbins=18, title=f"{counts.name} distribution", color_discrete_sequence=[TEAL])
            style_chart(fig)
            st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)

elif page == "Live Simulation":
    page_header("Live simulation", "Explore how the demo status responds to changing inputs.")
    st.info("Simulation only. These controls do not read biometric sensors or represent a clinical measurement.")
    controls = st.columns(3)
    load = controls[0].slider("Cognitive load", 0, 100, 65)
    focus = controls[1].slider("Focus level", 0, 100, 70)
    stress = controls[2].slider("Stress level", 0, 100, 35)
    status = "Lower" if load < 40 else "Moderate" if load < 75 else "Higher"
    metrics = st.columns(3)
    metrics[0].metric("Cognitive load", f"{load}%", status)
    metrics[1].metric("Focus level", f"{focus}%")
    metrics[2].metric("Stress level", f"{stress}%")
    sim = pd.DataFrame({"Signal": ["Cognitive load", "Focus level", "Stress level"], "Score": [load, focus, stress]})
    fig = px.bar(sim, x="Signal", y="Score", color="Signal", color_discrete_sequence=[TEAL, BLUE, AMBER], title="Current simulation readings", range_y=[0, 100], text="Score")
    fig.update_traces(texttemplate="%{text}%", textposition="outside", showlegend=False)
    style_chart(fig)
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)

elif page == "Cognitive Analysis":
    page_header("Cognitive analysis", "Compare numeric signals and inspect their distribution.")
    st.caption(f"Analysis source: {data_label} · Missing values are omitted from the selected charts.")
    numeric = active_data.select_dtypes(include="number")
    if numeric.empty:
        st.warning("No numeric columns are available. Upload a CSV with numeric measurements to continue.")
    else:
        choices = list(numeric.columns)
        defaults = [item[0] for item in [metric_stat(active_data, ("cognitive load", "load", "workload")), metric_stat(active_data, ("focus", "focus level")), metric_stat(active_data, ("stress", "stress level"))] if item]
        selected = st.multiselect("Signals to compare", choices, default=defaults or choices[:min(3, len(choices))])
        if selected:
            time_col = get_time_column(active_data)
            chart_frame = active_data.copy()
            chart_frame["Record"] = np.arange(1, len(chart_frame) + 1)
            x_col = time_col or "Record"
            smoothing = st.slider("Rolling average window", min_value=1, max_value=min(12, max(1, len(chart_frame))), value=min(3, max(1, len(chart_frame))), help="Smooth short-term variation while retaining the underlying measurements.")
            plot_frame = chart_frame[[x_col] + selected].melt(id_vars=x_col, var_name="Signal", value_name="Value").dropna(subset=["Value"])
            fig = px.line(plot_frame, x=x_col, y="Value", color="Signal", markers=True, title="Signal comparison", color_discrete_sequence=[TEAL, BLUE, AMBER, "#d68bff"])
            if smoothing > 1:
                for signal in selected:
                    rolled = chart_frame[signal].rolling(smoothing, min_periods=1).mean()
                    smooth_frame = pd.DataFrame({x_col: chart_frame[x_col], "Value": rolled, "Signal": f"{signal} · {smoothing}-record average"})
                    smooth_frame = smooth_frame.dropna(subset=["Value"])
                    fig.add_scatter(x=smooth_frame[x_col], y=smooth_frame["Value"], name=smooth_frame["Signal"].iloc[0], mode="lines", line={"dash": "dot"})
            style_chart(fig, 440)
            st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)
            left, right = st.columns(2)
            with left:
                field = st.selectbox("Inspect distribution", selected)
                fig = px.histogram(active_data, x=field, nbins=24, marginal="box", title=f"Distribution of {field}", color_discrete_sequence=[TEAL])
                style_chart(fig, 340)
                st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)
            with right:
                st.markdown("#### Descriptive summary")
                st.dataframe(numeric[selected].describe().T.round(2), width="stretch")
        else:
            st.info("Select at least one numeric signal to render the analysis.")

elif page == "Pattern Insights":
    page_header("Pattern insights", "Find relationships and changes across the available records.")
    st.caption("Correlations describe association in this dataset; they do not establish cause or predict burnout.")
    numeric = active_data.select_dtypes(include="number")
    if numeric.empty:
        st.warning("No numeric columns are available. Upload a CSV with numeric measurements to explore patterns.")
    else:
        selected = st.selectbox("Primary signal", list(numeric.columns), index=list(numeric.columns).index(find_metric_column(active_data, ("cognitive load", "load", "workload"))) if find_metric_column(active_data, ("cognitive load", "load", "workload")) in numeric.columns else 0)
        partner_options = [column for column in numeric.columns if column != selected]
        left, right = st.columns(2)
        frame = active_data.copy()
        frame["Record"] = np.arange(1, len(frame) + 1)
        time_col = get_time_column(frame)
        x_col = time_col or "Record"
        with left:
            fig = px.line(frame, x=x_col, y=selected, markers=True, title=f"{selected} across records", color_discrete_sequence=[TEAL])
            style_chart(fig)
            st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)
        with right:
            if partner_options:
                partner = st.selectbox("Compare with", partner_options)
                scatter_frame = frame[[selected, partner]].dropna()
                corr_value = scatter_frame[selected].corr(scatter_frame[partner]) if len(scatter_frame) > 1 else np.nan
                fig = px.scatter(scatter_frame, x=selected, y=partner, opacity=.78, title=f"{selected} vs {partner}", color_discrete_sequence=[BLUE])
                if len(scatter_frame) > 2 and scatter_frame[selected].nunique() > 1:
                    slope, intercept = np.polyfit(scatter_frame[selected], scatter_frame[partner], 1)
                    x_line = np.linspace(scatter_frame[selected].min(), scatter_frame[selected].max(), 50)
                    fig.add_scatter(x=x_line, y=slope * x_line + intercept, mode="lines", name="Linear fit", line={"color": AMBER, "dash": "dash"})
                style_chart(fig)
                st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)
                if pd.notna(corr_value):
                    st.metric("Pearson correlation", f"{corr_value:.2f}", help="Ranges from −1 (inverse linear association) to +1 (positive linear association).")
            else:
                fig = px.histogram(frame, x=selected, nbins=20, title=f"Distribution of {selected}", color_discrete_sequence=[BLUE])
                style_chart(fig)
                st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)
        if len(numeric.columns) >= 2:
            st.markdown("#### Correlation matrix")
            corr = numeric.corr(min_periods=2)
            heat = px.imshow(corr, text_auto=".2f", zmin=-1, zmax=1, color_continuous_scale="RdBu_r", aspect="auto", title="Pairwise numeric correlations")
            style_chart(heat, max(340, 80 * len(corr) + 120))
            st.plotly_chart(heat, width="stretch", config=PLOT_CONFIG)

elif page == "Decision Assistant":
    page_header("Decision assistant", "Simple threshold-based prompts for the demo metrics.")
    st.info("These rules are illustrative, not an AI model, diagnosis, or validated workplace recommendation.")
    user_load = st.slider("Current cognitive load", 0, 100, 50)
    if user_load >= 75:
        st.warning("Higher load selected. Consider pausing and checking how you feel before continuing.")
    elif user_load >= 40:
        st.info("Moderate load selected. A brief reset may help maintain a steady pace.")
    else:
        st.success("Lower load selected. Continue to check in with your own experience.")
    st.caption("The prompt is based only on the slider value and fixed example thresholds.")

elif page == "Dataset Analysis":
    page_header("Dataset analysis", "Upload a CSV to validate, explore and download your data.")
    st.caption("CSV files up to 10 MB · UTF-8 encoding · first row must contain unique column names.")
    uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"], help="Uploaded data stays in this Streamlit session and is used by the dashboard and analysis views.")
    if uploaded_file is not None:
        frame, errors, notes = csv_validation(uploaded_file.getvalue())
        if errors:
            for error in errors:
                st.error(error)
        else:
            st.session_state["cognitive_dataset"] = frame
            for note in notes:
                st.warning(note)
            st.success(f"Validated {len(frame):,} rows and {len(frame.columns):,} columns. This dataset now powers the analytics views.")
    frame = st.session_state.get("cognitive_dataset")
    if isinstance(frame, pd.DataFrame):
        st.markdown("#### Dataset overview")
        metrics = st.columns(4)
        metrics[0].metric("Rows", f"{len(frame):,}")
        metrics[1].metric("Columns", f"{len(frame.columns):,}")
        metrics[2].metric("Missing cells", f"{int(frame.isna().sum().sum()):,}")
        metrics[3].metric("Numeric fields", f"{len(frame.select_dtypes(include='number').columns):,}")
        st.markdown("#### Preview")
        st.dataframe(frame.head(12), width="stretch", hide_index=True)
        left, right = st.columns(2)
        with left:
            st.markdown("#### Missing values by column")
            missing = frame.isna().sum().rename("Missing").to_frame()
            missing["Missing %"] = (missing["Missing"] / max(1, len(frame)) * 100).round(1)
            st.dataframe(missing, width="stretch")
        with right:
            st.markdown("#### Descriptive statistics")
            st.dataframe(frame.describe(include="all").transpose(), width="stretch")
        numeric = frame.select_dtypes(include="number")
        if not numeric.empty:
            st.markdown("#### Explore a numeric field")
            chosen = st.selectbox("Field", list(numeric.columns), key="dataset_histogram_field")
            fig = px.histogram(frame, x=chosen, nbins=24, marginal="box", title=f"Distribution of {chosen}", color_discrete_sequence=[TEAL])
            style_chart(fig)
            st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)
            if len(numeric.columns) >= 2:
                heat = px.imshow(numeric.corr(min_periods=2), text_auto=".2f", zmin=-1, zmax=1, color_continuous_scale="RdBu_r", aspect="auto", title="Numeric correlation matrix")
                style_chart(heat, max(340, 80 * len(numeric.columns) + 120))
                st.plotly_chart(heat, width="stretch", config=PLOT_CONFIG)
        csv_bytes = frame.to_csv(index=False).encode("utf-8")
        st.download_button("Download validated CSV", csv_bytes, file_name="cognistream_dataset.csv", mime="text/csv", width="content")
    else:
        st.info("Upload a CSV to begin. The dashboard uses clearly labeled synthetic example data until a valid file is loaded.")
