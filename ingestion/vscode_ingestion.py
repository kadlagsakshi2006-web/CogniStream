import pandas as pd
import os

def fetch_vscode_activity():

    file_path = "data/raw/vscode_activity.csv"

    if not os.path.exists(file_path):
        print("Dataset not found!")
        return

    df = pd.read_csv(file_path, sep="\t")

    print("VS Code activity dataset loaded successfully!")
    print("Total events:", len(df))

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nDataset Preview:")
    print(df.head())

    print("\nActivity Summary:")
    print(df["activity_type"].value_counts())

    print("\nDeveloper Summary:")
    print(df["developer_id"].value_counts())

    print("\nActive Events:")
    print(df["is_active"].value_counts())

    print("\nVS Code ingestion completed successfully!")


if __name__ == "__main__":
    fetch_vscode_activity()