
import polars as pl
import os

print("\n========== DEVELOPER PRODUCTIVITY METRICS ==========\n")

# Dataset paths
GITHUB_FILE = "data/processed/github_cleaned.csv"
FLOW_FILE = "data/processed/flow_states.csv"
INTERRUPTION_FILE = "data/processed/interruptions.csv"

# Check dataset files
files = [GITHUB_FILE, FLOW_FILE, INTERRUPTION_FILE]

for file_path in files:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Dataset not found: {file_path}")

# Read datasets
github_df = pl.read_csv(GITHUB_FILE)
flow_df = pl.read_csv(FLOW_FILE)
interruption_df = pl.read_csv(INTERRUPTION_FILE)

# GitHub activity metrics
total_commits = github_df.height

# Flow state metrics
total_flow_sessions = flow_df.height

total_flow_minutes = (
    flow_df["duration_minutes"].sum() or 0
)

deep_flow_sessions = flow_df.filter(
    pl.col("flow_state")
    .cast(pl.String)
    .str.to_lowercase()
    .str.contains("deep")
).height

# Interruption metrics
total_interruptions = interruption_df.height

average_interruption_gap = (
    interruption_df["gap_minutes"].mean() or 0
)

# Display GitHub metrics
print("----- GitHub Activity -----")
print("Total GitHub Events:", total_commits)

# Display Flow State metrics
print("\n----- Flow State Metrics -----")
print("Total Flow Sessions:", total_flow_sessions)
print("Total Flow Time (minutes):", total_flow_minutes)
print("Deep Flow Sessions:", deep_flow_sessions)

# Display interruption metrics
print("\n----- Interruption Metrics -----")
print("Total Interruptions:", total_interruptions)
print(
    "Average Interruption Gap (minutes):",
    round(average_interruption_gap, 2)
)

# Developer-wise metrics
print("\n----- Developer-wise Flow Metrics -----")

developer_metrics = (
    flow_df.group_by("user_id")
    .agg([
        pl.len().alias("total_sessions"),
        pl.col("duration_minutes")
        .sum()
        .alias("total_flow_minutes")
    ])
    .sort("user_id")
)

print(developer_metrics)

# Create metrics summary
metrics_summary = pl.DataFrame(
    {
        "metric": [
            "Total GitHub Events",
            "Total Flow Sessions",
            "Total Flow Time (minutes)",
            "Deep Flow Sessions",
            "Total Interruptions",
            "Average Interruption Gap (minutes)"
        ],
        "value": [
            float(total_commits),
            float(total_flow_sessions),
            float(total_flow_minutes),
            float(deep_flow_sessions),
            float(total_interruptions),
            float(round(average_interruption_gap, 2))
        ]
    },
    schema_overrides={"value": pl.Float64}
)

# Save output
os.makedirs("data/processed", exist_ok=True)

output_file = "data/processed/developer_productivity_metrics.csv"

metrics_summary.write_csv(output_file)

print("\nMetrics saved successfully!")
print("Output file:", output_file)

print("\nDeveloper Productivity Metrics Completed!")
print("====================================================")
