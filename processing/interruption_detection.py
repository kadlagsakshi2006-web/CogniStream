
import polars as pl
import os
from datetime import datetime

DATA_DIR = "data/raw"
OUTPUT_DIR = "data/processed"

INTERRUPTION_GAP_MINUTES = 30

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Starting Interruption Detection...")


def find_column(df, candidates):
    for column in df.columns:
        if column.lower() in candidates:
            return column
    return None


def load_activity(file_path, source, separator=","):

    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return []

    df = pl.read_csv(file_path, separator=separator)

    time_col = find_column(
        df,
        ["timestamp", "created_at", "event_time", "time"]
    )

    user_col = find_column(
        df,
        ["user_id", "developer_id", "username", "user"]
    )

    if not time_col or not user_col:
        print(f"Required columns missing in {source}")
        return []

    events = []

    for row in df.iter_rows(named=True):
        try:
            timestamp = str(row[time_col]).replace("Z", "+00:00")
            event_time = datetime.fromisoformat(timestamp)

            events.append({
                "user_id": str(row[user_col]),
                "timestamp": event_time,
                "source": source
            })

        except (ValueError, TypeError):
            continue

    return events


# Load activity data
events = []

events.extend(
    load_activity(
        f"{DATA_DIR}/slack_activity.csv",
        "Slack"
    )
)

events.extend(
    load_activity(
        f"{DATA_DIR}/vscode_activity.csv",
        "VS Code",
        separator="\t"
    )
)

if not events:
    raise ValueError("No valid activity events found.")

# Sort events
events.sort(
    key=lambda x: (x["user_id"], x["timestamp"])
)

# Detect interruptions
interruptions = []

for index in range(1, len(events)):

    previous = events[index - 1]
    current = events[index]

    if previous["user_id"] != current["user_id"]:
        continue

    gap = (
        current["timestamp"] - previous["timestamp"]
    ).total_seconds() / 60

    if gap > INTERRUPTION_GAP_MINUTES:

        interruptions.append({
            "user_id": current["user_id"],
            "last_activity_time": previous["timestamp"].isoformat(),
            "next_activity_time": current["timestamp"].isoformat(),
            "gap_minutes": round(gap, 2),
            "previous_source": previous["source"],
            "next_source": current["source"],
            "interruption_type": "Long Activity Gap"
        })


# Display and save results
print("\n========== INTERRUPTION RESULTS ==========")

if interruptions:

    result_df = pl.DataFrame(interruptions)

    print(result_df)

    output_file = f"{OUTPUT_DIR}/interruptions.csv"
    result_df.write_csv(output_file)

    print("\nTotal Interruptions:", result_df.height)
    print("Saved to:", output_file)

else:
    print("No interruptions detected.")

print("\nInterruption Detection Completed Successfully!")
print("============================================")
