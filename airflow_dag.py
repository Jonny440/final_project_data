import pandas as pd
from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG(
    dag_id="chacomer_gym",
    start_date=pd.Timestamp("2025-01-01", tz="UTC"),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    default_args={"cwd": "/opt/project", "retries": 2, "retry_delay": pd.Timedelta(minutes=2)},
) as dag:
    scrape = BashOperator(task_id="scrape", bash_command="python -m src.scraper")
    clean = BashOperator(task_id="clean", bash_command="python -m src.cleaner")
    load = BashOperator(task_id="load", bash_command="python -m src.loader")
    scrape >> clean >> load
