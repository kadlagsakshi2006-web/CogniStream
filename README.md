# CogniStream

CogniStream is a Streamlit dashboard for exploring cognitive workload, focus, and stress measurements. It includes a reproducible synthetic-data demo, an interactive simulation, and a CSV upload workflow for descriptive analysis.

> **Project status:** internship demonstration/prototype. It does not connect to biometric sensors, run a trained AI model, or provide clinical or validated burnout assessments. Dashboard insights are descriptive and depend on the selected data.

## Features

- **Dashboard:** headline summaries, interactive signal trends, and a load distribution view. Uses clearly labeled synthetic data until a valid CSV is uploaded.
- **Live Simulation:** sliders for cognitive load, focus, and stress with threshold-based status feedback.
- **Cognitive Analysis:** compare selected numeric fields, inspect rolling averages and distributions, and view descriptive statistics.
- **Pattern Insights:** explore trends, scatter plots, a simple linear fit, Pearson correlation, and a numeric correlation matrix.
- **Decision Assistant:** illustrative prompts based on fixed cognitive-load thresholds; not a predictive model.
- **Dataset Analysis:** upload, validate, preview, summarize, visualize, and download a CSV. A valid upload is also used by the other analytics views for the current Streamlit session.


## Requirements

- Python 3.10 or newer
- Packages listed in `requirements.txt`

## Run locally

From this repository directory:

```bash
python -m venv .venv
```

Activate the environment, then install dependencies and start Streamlit:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Streamlit prints a local URL in the terminal. The dashboard starts with deterministic synthetic example data; use **Dataset Analysis** to load a CSV.

## CSV format and validation

- CSV files must be **10 MB or smaller** and encoded as UTF-8 (a UTF-8 BOM is also accepted).
- The first row must contain non-empty, unique column names. Empty, unnamed, or duplicate columns are rejected.
- At least one data row is required. Missing values are reported and omitted from the relevant chart or statistic.
- Numeric fields are available for histograms, comparisons, and correlation views. Date/time columns are parsed when their names include `date`, `time`, or `timestamp` and at least 80% of their values parse successfully.
- Values outside 0–100 produce a note so users can confirm units; they are not automatically clipped or changed.
- Cognitive metric summaries are recognized from common names such as `Cognitive Load`, `Load`, `Workload`, `Focus`, and `Stress`. Other numeric columns remain explorable as generic signals.

Uploaded data is held in Streamlit session state while the session is active and can be cleared from the sidebar. The app does not persist uploads to a database.

## Project layout

```text
CogniStream/
├── app.py             # Streamlit application and analytics views
├── requirements.txt   # Python dependencies
├── README.md          # Setup, features, and data notes
├── assets/            # Reserved for dashboard assets (currently empty)
├── data/              # Reserved for example datasets (currently empty)
├── pages/             # Reserved for future multipage modules (currently empty)
├── reports/           # Reserved for generated reports (currently empty)
└── src/               # Reserved for future reusable modules (currently empty)
```

## Limitations and next steps

This prototype uses simple descriptive statistics and fixed thresholds. It has no real-time ingestion, user accounts, database, model training, model evaluation, or alert delivery. Before using it for research or operational decisions, define and validate the measurements, collection protocol, consent and privacy handling, model/threshold performance, and appropriate review process.


## Project Development Update

CogniStream is an AI-based cognitive load monitoring and analytics platform developed using Python and Streamlit. The project provides interactive modules such as Dashboard, Live Simulation, Cognitive Analysis, Pattern Insights, Decision Assistant, and Dataset Analysis. It helps users explore cognitive data through visualizations, statistical analysis, and meaningful insights. The platform also includes data validation, CSV file handling, trend analysis, and interactive charts to make data analysis easier and more effective. Continuous improvements are being made to enhance the user interface, functionality, and overall user experience.

Improved dashboard layout, enhanced data visualization, refined metric cards, and optimized user interface for better analytics experience.

📊 Project Development & Key Improvements

CogniStream is continuously improved to provide a better understanding of cognitive load through interactive data analytics and visualization.

Recent Improvements

- Enhanced dashboard design with a modern dark-themed interface.
- Improved data visualization using interactive Plotly charts.
- Added data validation for uploaded CSV files.
- Improved Cognitive Analysis with signal comparisons and rolling averages.
- Enhanced Pattern Insights with statistical distributions and correlation analysis.
- Added reproducible synthetic demo data for testing and demonstration.

Technical Highlights

- Python: Core programming and data processing.
- Pandas & NumPy: Data manipulation and numerical analysis.
- Plotly: Interactive charts and visualizations.
- Streamlit: Interactive web application development.

Project Objective

The main objective of CogniStream is to transform cognitive-related data into meaningful insights through data analysis, visualization, and interactive analytics.

Future Scope

- Integration of real-time cognitive data.
- Advanced machine learning-based predictions.
- Improved cognitive pattern detection.
- Automated analytical reports.

Developed as part of an AI & Data Analytics Internship Project.

## Project Development Update – 26 December 2026

- Improved project documentation and overall readability.
- Updated project structure and module descriptions.
- Added clear explanations of dashboard features.
- Documented data analysis and visualization capabilities.
- Improved setup instructions for easy project execution.

Project Status: Development and documentation improvements are ongoing.