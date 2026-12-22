
import polars as pl
import json
import os

print("\n========== DATA QUALITY VALIDATION ==========\n")

datasets = {
    "Slack Activity": ("data/raw/slack_activity.csv", ","),
    "VS Code Activity": ("data/raw/vscode_activity.csv", "\t"),
    "GitHub Cleaned": ("data/processed/github_cleaned.csv", ","),
    "Flow States": ("data/processed/flow_states.csv", ","),
    "Interruptions": ("data/processed/interruptions.csv", ",")
}

total_records = 0
passed_datasets = 0
attention_datasets = 0

for name, (file_path, separator) in datasets.items():

    print(f"\nChecking: {name}")

    if not os.path.exists(file_path):
        print("ERROR: File not found!")
        attention_datasets += 1
        continue

    try:
        df = pl.read_csv(file_path, separator=separator)

        total = df.height
        columns = df.columns
        null_counts = df.null_count().row(0)
        missing = sum(null_counts)
        duplicates = total - df.unique().height

        print("Total Records:", total)
        print("Total Columns:", len(columns))

        print("\nMissing Values by Column:")
        for column, count in zip(columns, null_counts):
            if count > 0:
                print(f"{column}: {count}")
        
        if missing == 0:
            print("No missing values found.")

        print("\nTotal Missing Values:", missing)
        print("Duplicate Records:", duplicates)

        if missing == 0 and duplicates == 0:
            print("Status: PASSED")
            passed_datasets += 1
        else:
            print("Status: NEEDS ATTENTION")
            attention_datasets += 1

        total_records += total

    except Exception as error:
        print("Validation Error:", error)
        attention_datasets += 1

# Validate raw GitHub JSON
print("\nChecking: Raw GitHub JSON")

try:
    with open("data/raw/github_activity.json", "r", encoding="utf-8") as file:
        github_data = json.load(file)

    if isinstance(github_data, list):
        print("Total GitHub Events:", len(github_data))
        print("Status: PASSED")
    else:
        print("Status: INVALID FORMAT")
        attention_datasets += 1

except Exception as error:
    print("GitHub JSON Error:", error)
    attention_datasets += 1

print("\n========== VALIDATION SUMMARY ==========")
print("Total CSV Records Checked:", total_records)
print("Datasets Passed:", passed_datasets)
print("Datasets Needing Attention:", attention_datasets)
print("Data Quality Validation Completed!")
print("========================================")
