# Flowlytics

Flowlytics loads real retail invoice lines into PostgreSQL and lets you watch
them arrive in a browser replay, with adjustable speed, pause/resume controls,
and live totals for the replay.

![Flowlytics transaction replay paused with seven invoice lines](docs/images/flowlytics-replay.png)

**Architecture:** Excel → Python loader → PostgreSQL → FastAPI → browser replay

The verified Online Retail dataset contains **541,909 invoice lines across
25,900 invoice numbers**. The browser replays the earliest 100 historical lines
in timestamp order at adjustable speed. Replay totals cover only the lines
shown; forecasting and inventory analytics are not implemented.

## Run locally

Prerequisites: Python 3.10 or later, PostgreSQL running on `127.0.0.1:5432`,
and `curl` and `unzip` for the dataset download. The loader expects the workbook
at `data/raw/Online Retail.xlsx`.

The workbook is from the [UCI Machine Learning Repository's Online Retail
dataset](https://archive.ics.uci.edu/dataset/352/online+retail), credited to
Daqing Chen. Download and extract it:

```bash
mkdir -p data/raw
curl -fL 'https://archive.ics.uci.edu/static/public/352/online+retail.zip' -o /tmp/flowlytics-online-retail.zip
unzip -o /tmp/flowlytics-online-retail.zip -d data/raw
```

Set up the environment, create an empty database and its tables, then load the
workbook:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
createdb flowlytics
psql -d flowlytics -f database/schema.sql
.venv/bin/python -m scripts.inspect_dataset
.venv/bin/python -m scripts.load_dataset
```

The loader verifies the source counts and commits the import as one transaction.
It refuses to load if either table already contains rows and leaves existing
data unchanged; it does not append or clear tables. To replay ten lines in the
terminal, run `.venv/bin/python -m scripts.replay_transactions`.

Start the browser dashboard:

```bash
.venv/bin/python -m uvicorn scripts.dashboard:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

## Project notes

- [Dataset profile](docs/dataset-profile.md)
- [Project report](docs/project-report.md)
