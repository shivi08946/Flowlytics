from pathlib import Path

import psycopg
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DASHBOARD_FILE = PROJECT_ROOT / "dashboard" / "index.html"
DATABASE_CONNECTION = "host=127.0.0.1 port=5432 dbname=flowlytics"
REPLAY_QUERY = """
    SELECT
        invoice_timestamp,
        spreadsheet_row_number,
        invoice_no,
        stock_code,
        description,
        quantity,
        unit_price
    FROM invoice_lines
    ORDER BY invoice_timestamp, spreadsheet_row_number
    LIMIT %s
"""

app = FastAPI(title="Flowlytics Live Dashboard")


class ReplayLine(BaseModel):
    timestamp: str
    spreadsheet_row_number: int
    invoice_no: str
    stock_code: str
    description: str | None
    quantity: int
    unit_price: str


@app.get("/", include_in_schema=False)
def dashboard() -> FileResponse:
    return FileResponse(DASHBOARD_FILE, media_type="text/html")


@app.get("/api/replay-lines", response_model=list[ReplayLine])
def replay_lines(
    limit: int = Query(default=100, ge=1, le=1000),
) -> list[ReplayLine]:
    try:
        with psycopg.connect(DATABASE_CONNECTION) as connection:
            with connection.transaction():
                with connection.cursor() as cursor:
                    cursor.execute("SET TRANSACTION READ ONLY")
                    cursor.execute(REPLAY_QUERY, (limit,))
                    return [
                        ReplayLine(
                            timestamp=row[0].isoformat(sep=" "),
                            spreadsheet_row_number=row[1],
                            invoice_no=row[2],
                            stock_code=row[3],
                            description=row[4],
                            quantity=row[5],
                            unit_price=str(row[6]),
                        )
                        for row in cursor
                    ]
    except psycopg.Error as error:
        raise HTTPException(
            status_code=503,
            detail=f"Could not read replay lines from PostgreSQL: {error}",
        ) from error
