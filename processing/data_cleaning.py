import polars as pl
import os

DATA_DIR = "data/raw"


def clean_csv(file_path, separator=","):
    print(f"\nProcessing: {file_path}")

    if os.path.exists(file_path):

        df = pl.read_csv(file_path, separator=separator)

        print("\nOriginal Data:")
        print(df.head())

        df = df.unique()
        df = df.drop_nulls()

        print("\nCleaned Data:")
        print(df.head())

        print("\nTotal Cleaned Records:", df.height)

        return df

    else:
        print(f"File not found: {file_path}")
        return None


# Clean Slack Activity Data
slack_data = clean_csv(
    f"{DATA_DIR}/slack_activity.csv",
    separator=","
)

# Clean VS Code Activity Data
vscode_data = clean_csv(
    f"{DATA_DIR}/vscode_activity.csv",
    separator="\t"
)

print("\n================================")
print("Data Cleaning Completed Successfully!")
print("================================")