
import polars as pl
import json
import os

FILE_PATH = "data/raw/github_activity.json"
OUTPUT_PATH = "data/processed/github_cleaned.csv"

print("Starting GitHub Data Cleaning...")

# Step 1: Read GitHub JSON data
with open(FILE_PATH, "r", encoding="utf-8") as file:
    data = json.load(file)

print(f"\nTotal Original Events: {len(data)}")

# Step 2: Extract required fields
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

# Step 3: Convert data into Polars DataFrame
df = pl.DataFrame(records)

print("\nOriginal GitHub Data:")
print(df)

# Step 4: Clean data
df = df.unique().drop_nulls()

print("\nCleaned GitHub Data:")
print(df)

# Step 5: Create processed folder
os.makedirs("data/processed", exist_ok=True)

# Step 6: Save cleaned data as CSV
df.write_csv(OUTPUT_PATH)

# Step 7: Display summary
print("\n========== GITHUB CLEANING SUMMARY ==========")
print("Original Records:", len(data))
print("Cleaned Records:", df.height)
print("Removed Records:", len(data) - df.height)
print("Output File:", OUTPUT_PATH)

print("\nGitHub Data Cleaning Completed Successfully!")
print("============================================")

