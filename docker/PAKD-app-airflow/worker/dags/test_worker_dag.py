from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator


with DAG(
    dag_id="test_worker_dag",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["test", "worker"],
) as dag:
    print_context = BashOperator(
        task_id="print_context",
        bash_command="""
        echo "Hola desde el worker"
        echo "hostname: $(hostname)"
        echo "fecha: $(date)"
        echo "usuario: $(whoami)"
        """,
    )
