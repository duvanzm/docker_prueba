"""
DAG alternativa para ejecutar el pipeline ELT de Emausoft Analysis.
Versión simplificada usando BashOperator - ejecuta pipeline.py directamente.
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

# Definir argumentos por defecto
default_args = {
    'owner': 'duvan',
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
    'start_date': datetime(2024, 1, 1),
}

# Crear DAG
dag = DAG(
    dag_id='elt_emausoft_simple',
    default_args=default_args,
    description='Pipeline ELT de Emausoft Analysis (versión simple)',
    schedule_interval='@daily',  # Ejecutar diariamente
    catchup=False,
    tags=['emausoft', 'analytics', 'elt', 'simple'],
)

EMAUSOFT_PATH = "/home/cohorte5/Documentos/Duvan/Prueba_Analysis/Emausoft-analysis"

# Ejecutar el pipeline completo
ejecutar_pipeline = BashOperator(
    task_id='ejecutar_pipeline_completo',
    bash_command=f"""
    cd {EMAUSOFT_PATH} && \
    python pipeline.py
    """,
    dag=dag,
)

# Alternativa: ejecutar pasos individuales si necesitas paralelismo
paso_1_eda = BashOperator(
    task_id='paso_1_eda',
    bash_command=f"cd {EMAUSOFT_PATH} && python pipeline.py --step 1",
    dag=dag,
)

paso_2_limpieza = BashOperator(
    task_id='paso_2_limpieza',
    bash_command=f"cd {EMAUSOFT_PATH} && python pipeline.py --step 2",
    dag=dag,
)

paso_3_analisis = BashOperator(
    task_id='paso_3_analisis',
    bash_command=f"cd {EMAUSOFT_PATH} && python pipeline.py --step 3",
    dag=dag,
)

paso_4_sql = BashOperator(
    task_id='paso_4_sql',
    bash_command=f"cd {EMAUSOFT_PATH} && python pipeline.py --step 4",
    dag=dag,
)

# Dependencias
paso_1_eda >> paso_2_limpieza >> paso_3_analisis >> paso_4_sql
