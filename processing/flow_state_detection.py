import polars as pl
import os
from datetime import datetime

# Configuration
DATA_DIR = "data/raw"
OUTPUT_DIR = "data/processed"

FLOW_GAP_MINUTES = 30
MIN_FLOW_MINUTES = 25

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Starting Flow State Detection...")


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

    if not time_col:
        print(f"Timestamp column missing in {source}")
        return []

    if not user_col:
        print(f"User column missing in {source}")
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


# Load Slack and VS Code activities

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
    raise ValueError(
        "No valid activity events found. Check timestamp and user columns."
    )


# Sort events by user and timestamp

events.sort(
    key=lambda x: (x["user_id"], x["timestamp"])
)


# Detect Flow States

flow_sessions = []
current_user = None
session_start = None
last_event = None
event_count = 0


def save_session():

    if session_start is None:
        return

    duration = (
        last_event - session_start
    ).total_seconds() / 60

    if duration >= MIN_FLOW_MINUTES:

        flow_sessions.append({
            "user_id": current_user,
            "start_time": session_start.isoformat(),
            "end_time": last_event.isoformat(),
            "duration_minutes": round(duration, 2),
            "event_count": event_count,
            "flow_state": "Deep Flow"
        })


for event in events:

    user = event["user_id"]
    timestamp = event["timestamp"]

    if current_user != user:

        save_session()

        current_user = user
        session_start = timestamp
        last_event = timestamp
        event_count = 1

    else:

        gap = (
            timestamp - last_event
        ).total_seconds() / 60

        if gap > FLOW_GAP_MINUTES:

            save_session()

            session_start = timestamp
            event_count = 1

        else:
            event_count += 1

        last_event = timestamp


# Save final session

save_session()


# Display Results

print("\n========== FLOW STATE RESULTS ==========")

if flow_sessions:

    result_df = pl.DataFrame(flow_sessions)

    print(result_df)

    output_file = f"{OUTPUT_DIR}/flow_states.csv"

    result_df.write_csv(output_file)

    print("\nFlow State Detection Completed!")
    print("Total Flow Sessions:", result_df.height)
    print("Saved to:", output_file)

else:

    print("No Deep Flow sessions detected.")
    print("Try reviewing the activity timestamps.")

print("\n========================================")