
import os
import json
import polars as pl
import clickhouse_connect

# ClickHouse connection
password = os.getenv("CLICKHOUSE_PASSWORD")

if not password:
    raise ValueError("CLICKHOUSE_PASSWORD environment variable is missing!")

client = clickhouse_connect.get_client(
    host="localhost",
    port=8123,
    username="cognistream_user",
    password=password,
    database="cognistream"
)

print("Connected to ClickHouse successfully!")


def load_data(table_name, df):

    # Remove duplicate records
    df = df.unique()

    # Convert all columns to String
    df = df.with_columns(
        pl.all().cast(pl.String, strict=False)
    ).fill_null("")

    columns = df.columns

    # Create table
    column_definitions = ", ".join(
        [f"`{column}` String" for column in columns]
    )

    client.command(f"""
        DROP TABLE IF EXISTS {table_name}
    """)

    client.command(f"""
        CREATE TABLE {table_name} (
            {column_definitions}
        )
        ENGINE = MergeTree
        ORDER BY tuple()
    """)

    # Insert records
    if df.height > 0:
        client.insert(
            table_name,
            df.rows(),
            column_names=columns
        )

    print(f"{table_name} loaded successfully!")
    print("Total records:", df.height)


# --------------------------------
# 1. Slack Data
# --------------------------------

print("\nLoading Slack data...")

slack_df = pl.read_csv("data/raw/slack_activity.csv")

load_data("slack_activity", slack_df)


# --------------------------------
# 2. VS Code Data
# --------------------------------

print("\nLoading VS Code data...")

vscode_df = pl.read_csv(
    "data/raw/vscode_activity.csv",
    separator="\t"
)

load_data("vscode_activity", vscode_df)


# --------------------------------
# 3. GitHub Data
# --------------------------------

print("\nLoading GitHub data...")

with open(
    "data/raw/github_activity.json",
    "r",
    encoding="utf-8"
) as file:
    github_data = json.load(file)

github_records = []

for event in github_data:

    payload = event.get("payload", {})
    actor = event.get("actor", {})
    repo = event.get("repo", {})

    github_records.append({
        "event_id": event.get("id"),
        "event_type": event.get("type"),
        "username": actor.get("login"),
        "repository": repo.get("name"),
        "action": payload.get("action", ""),
        "branch": payload.get("ref", ""),
        "is_public": event.get("public"),
        "created_at": event.get("created_at")
    })

github_df = pl.DataFrame(github_records)

load_data("github_activity", github_df)


# --------------------------------
# Verify Records
# --------------------------------

print("\n========== ClickHouse Records ==========")

for table in [
    "slack_activity",
    "vscode_activity",
    "github_activity"
]:
    result = client.query(
        f"SELECT count() FROM {table}"
    )

    print(f"{table}: {result.result_rows[0][0]} records")


print("\n========================================")
print("All Data Loaded Successfully!")
print("========================================")

client.close()
