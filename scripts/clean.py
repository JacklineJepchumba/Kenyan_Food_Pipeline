"""
clean.py
Transforms Bronze layer data (raw_food_prices) into the Silver layer
(silver_food_prices) by adding derived time columns and enforcing
validated constraints.
"""

import logging
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

SOURCE_TABLE = "raw_food_prices"
TARGET_TABLE = "silver_food_prices"


def get_engine():
    """Create and return a SQLAlchemy engine for our PostgreSQL database."""
    connection_string = (
        f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
    return create_engine(connection_string)


def extract_bronze(engine, table_name: str) -> pd.DataFrame:
    """Read all rows from the Bronze table into a DataFrame."""
    logger.info(f"Reading from {table_name}")
    df = pd.read_sql_table(table_name, engine)
    logger.info(f"Read {len(df)} rows from {table_name}")
    return df


def add_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Add year and month columns derived from the date column."""
    df["year"] = pd.to_datetime(df["date"]).dt.year
    df["month"] = pd.to_datetime(df["date"]).dt.month
    logger.info("Derived year and month columns from date")
    return df


def select_silver_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Select and order columns to match the silver_food_prices schema."""
    columns = [
        "date", "year", "month", "admin1", "admin2", "market", "market_id",
        "latitude", "longitude", "category", "commodity", "commodity_id",
        "unit", "priceflag", "pricetype", "currency", "price", "usdprice"
    ]
    return df[columns]


def load_to_silver(df: pd.DataFrame, engine, table_name: str) -> None:
    """Load the cleaned DataFrame into the Silver table."""
    try:
        df.to_sql(
            table_name,
            engine,
            if_exists="append",
            index=False,
            method="multi",
            chunksize=1000
        )
        logger.info(f"Successfully loaded {len(df)} rows into {table_name}")
    except Exception as e:
        logger.error(f"Failed to load data into {table_name}: {e}")
        raise


def main():
    engine = get_engine()
    df = extract_bronze(engine, SOURCE_TABLE)
    df = add_derived_columns(df)
    df = select_silver_columns(df)
    load_to_silver(df, engine, TARGET_TABLE)


if __name__ == "__main__":
    main()
