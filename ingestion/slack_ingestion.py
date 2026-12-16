import pandas as pd
import os

def fetch_slack_activity():
    file_path = "data/raw/slack_activity.csv"

    if not os.path.exists(file_path):
        print("CSV dataset not found!")
        return

    df = pd.read_csv(file_path)

    print("Slack dataset loaded successfully!")
    print("Total events:", len(df))
    print(df.head())

if __name__ == "__main__":
    fetch_slack_activity()