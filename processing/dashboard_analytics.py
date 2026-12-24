
import polars as pl
import json
import os

print("\n========== DASHBOARD ANALYTICS PREPARATION ==========\n")

DATA_DIR = "data/processed"

METRICS_FILE = os.path.join(DATA_DIR, "developer_productivity_metrics.csv")
FLOW_FILE = os.path.join(DATA_DIR, "flow_states.csv")
INTERRUPTION_FILE = os.path.join(DATA_DIR, "interruptions.csv")

# Check required files
required_files = [METRICS_FILE, FLOW_FILE, INTERRUPTION_FILE]

for file_path in required_files:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Required file not found: {file_path}")

# Read datasets
metrics_df = pl.read_csv(METRICS_FILE)
flow_df = pl.read_csv(FLOW_FILE)
interruption_df = pl.read_csv(INTERRUPTION_FILE)

# Prepare productivity metrics
productivity_metrics = {
    row["metric"]: row["value"]
    for row in metrics_df.to_dicts()
}

# Prepare flow state analytics
flow_analytics = {
    "total_sessions": flow_df.height,
    "total_flow_minutes": float(
        flow_df["duration_minutes"].sum() or 0
    ),
    "average_flow_minutes": round(
        float(flow_df["duration_minutes"].mean() or 0), 2
    ),
    "developer_count": flow_df["user_id"].n_unique()
}

# Prepare interruption analytics
interruption_analytics = {
    "total_interruptions": interruption_df.height,
    "average_gap_minutes": round(
        float(interruption_df["gap_minutes"].mean() or 0), 2
    ),
    "interruption_types": {
        str(row["interruption_type"]): row["count"]
        for row in interruption_df.group_by("interruption_type")
        .agg(pl.len().alias("count"))
        .to_dicts()
    }
}

# Combine dashboard data
dashboard_data = {
    "project": "CogniStream",
    "dashboard_title": "Developer Productivity Dashboard",
    "productivity_metrics": productivity_metrics,
    "flow_analytics": flow_analytics,
    "interruption_analytics": interruption_analytics
}

# Export dashboard JSON
output_file = os.path.join(DATA_DIR, "dashboard_analytics.json")

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(dashboard_data, file, indent=4)

print("Dashboard analytics generated successfully!")
print("Output file:", output_file)
print("\n========== DASHBOARD ANALYTICS COMPLETED ==========")
