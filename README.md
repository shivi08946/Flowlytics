# Flowlytics
A real-time e-commerce analytics platform designed to process transaction data, monitor inventory, forecast demand and provide actionable business insights through interactive dashboards and event-driven data pipelines.






Local development setup started.

## Project documentation

- [Project report](docs/project-report.md)
- [Dataset profile](docs/dataset-profile.md)

## Run the live dashboard

Install the project dependencies and make sure the local PostgreSQL server and
`flowlytics` database are running:

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn scripts.dashboard:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). The dashboard replays the
earliest 100 invoice lines at 120× by default; use its controls to change speed,
pause, resume, or reset.
