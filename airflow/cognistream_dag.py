from datetime import datetime
import os
import subprocess
import sys

from airflow import DAG
from airflow.operators.python import PythonOperator


# Project root directory
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

PYTHON_EXECUTABLE = sys.executable


# Function to run ingestion scripts
def run_ingestion(script_name):

    script_path = os.path.join(
        PROJECT_ROOT,
        "ingestion",
        script_name
    )

    print(f"Starting {script_name}...")

    subprocess.run(
        [PYTHON_EXECUTABLE, script_path],
        cwd=PROJECT_ROOT,
        check=True
    )

    print(f"{script_name} completed successfully!")


# GitHub ingestion
def github_ingestion():
    run_ingestion("github_ingestion.py")


# Slack ingestion
def slack_ingestion():
    run_ingestion("slack_ingestion.py")


# VS Code ingestion
def vscode_ingestion():
    run_ingestion("vscode_ingestion.py")


# Create Airflow DAG
with DAG(
    dag_id="cognistream_data_pipeline",
    description="CogniStream automated data ingestion pipeline",
    start_date=datetime(2026, 12, 17),
    schedule="@daily",
    catchup=False,
    tags=["CogniStream", "Ingestion"]
) as dag:

    github_task = PythonOperator(
        task_id="github_ingestion",
        python_callable=github_ingestion
    )

    slack_task = PythonOperator(
        task_id="slack_ingestion",
        python_callable=slack_ingestion
    )

    vscode_task = PythonOperator(
        task_id="vscode_ingestion",
        python_callable=vscode_ingestion
    )

    # Task execution order
    github_task >> slack_task >> vscode_task