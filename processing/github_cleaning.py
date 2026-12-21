import polars as pl
import json

FILE_PATH = "data/raw/github_activity.json"

print("Processing GitHub JSON data...")

# Read JSON file
with open(FILE_PATH, "r", encoding="utf-8") as file:
    data = json.load(file)

# Extract required fields
records = []

for event in data:
    payload = event.get("payload", {})
    actor = event.get("actor", {})
    repo = event.get("repo", {})

    records.append({
        "event_id": event.get("id"),
        "event_type": event.get("type"),
        "username": actor.get("login"),
        "repository": repo.get("name"),
        "action": payload.get("action", ""),
        "branch": payload.get("ref", ""),
        "is_public": event.get("public"),
        "created_at": event.get("created_at")
    })

# Convert into Polars DataFrame
df = pl.DataFrame(records)

print("\nOriginal GitHub Data:")
print(df)

# Clean data
df = df.unique().drop_nulls()

print("\nCleaned GitHub Data:")
print(df)

print("\nTotal GitHub Records:", df.height)

print("\nGitHub Data Cleaning Completed Successfully!")