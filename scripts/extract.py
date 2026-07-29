"""
extract.py
Incrementally loads new rows from the CSV into raw_food_prices,
based on the max date already loaded (watermark).
"""

import logging
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

CSV_PATH = "data/wfp_food_prices_ken.csv"
TABLE_NAME = "raw_food_prices"


def get_engine():
    connection_string = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    return create_engine(connection_string)


def get_watermark(engine, table_name: str):
    """Get the max date already loaded into the table (None if table is empty)."""
    with engine.connect() as conn:
        result = conn.execute(text(f"SELECT MAX(date) FROM {table_name}"))
        return result.scalar()


def extract_csv(csv_path: str) -> pd.DataFrame:
    logger.info(f"Reading CSV from {csv_path}")
    df = pd.read_csv(csv_path, parse_dates=["date"])
    logger.info(f"Read {len(df)} total rows from CSV")
    return df


def filter_new_rows(df: pd.DataFrame, watermark) -> pd.DataFrame:
    """Keep only rows newer than the watermark (full load if watermark is None)."""
    if watermark is None:
        logger.info("No watermark found — performing full load")
        return df
    new_df = df[df["date"] > pd.Timestamp(watermark)]
    logger.info(f"Watermark = {watermark}. {len(new_df)} new rows to load")
    return new_df


def load_to_bronze(df: pd.DataFrame, engine, table_name: str) -> None:
    if df.empty:
        logger.info("No new rows to load — skipping")
        return
    df.to_sql(table_name, engine, if_exists="append", index=False, method="multi", chunksize=1000)
    logger.info(f"Successfully loaded {len(df)} new rows into {table_name}")


def main():
    engine = get_engine()
    watermark = get_watermark(engine, TABLE_NAME)
    df = extract_csv(CSV_PATH)
    new_df = filter_new_rows(df, watermark)
    load_to_bronze(new_df, engine, TABLE_NAME)


if __name__ == "__main__":
    main()
