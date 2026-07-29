from datetime import datetime
from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_DIR = "/home/userjackline/Kenyan-Food-Pipeline"

default_args = {
    "owner": "jackline",
    "retries": 2,
}

with DAG(
    dag_id="kenyan_food_pipeline",
    default_args=default_args,
    description="End-to-end Medallion pipeline for Kenyan food prices",
    schedule=None,
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["capstone"],
) as dag:

    extract = BashOperator(
        task_id="extract_bronze",
        bash_command=f"cd {PROJECT_DIR} && source venv/bin/activate && python scripts/extract.py",
    )

    clean = BashOperator(
        task_id="clean_silver",
        bash_command=f"cd {PROJECT_DIR} && source venv/bin/activate && python scripts/clean.py",
    )

    dbt_run = BashOperator(
        task_id="dbt_run_marts",
        bash_command=f"cd {PROJECT_DIR}/dbt/kenyan_food_dbt && source ../../venv/bin/activate && dbt run",
    )

    extract >> clean >> dbt_run
