"""
DAG para ejecutar el pipeline ELT de Emausoft Analysis.
Ejecuta los 4 pasos del análisis de forma secuencial con monitoreo.
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.utils.decorators import task
import sys
import os

# Agregar la ruta del pipeline de Emausoft
EMAUSOFT_PATH = "/home/cohorte5/Documentos/Duvan/Simulacro/Prueba_Analysis/Emausoft-analysis"
sys.path.insert(0, EMAUSOFT_PATH)

# Definir argumentos por defecto
default_args = {
    'owner': 'duvan',
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
    'start_date': datetime(2024, 1, 1),
}

# Crear DAG
dag = DAG(
    dag_id='elt_emausoft_pipeline',
    default_args=default_args,
    description='Pipeline ELT de Emausoft Analysis - EDA, Limpieza, Análisis, SQL',
    schedule_interval='@daily',  # Ejecutar diariamente
    catchup=False,
    tags=['emausoft', 'analytics', 'elt'],
)


def run_eda():
    """Ejecuta el paso 1: EDA (Exploración de Datos)"""
    print("\n" + "="*60)
    print("  PASO 1: EDA — Exploración de datos")
    print("="*60)
    os.chdir(EMAUSOFT_PATH)
    from scripts import step_01_eda
    step_01_eda.run()
    print("✓ EDA completado")


def run_limpieza():
    """Ejecuta el paso 2: Limpieza, APIs e integración"""
    print("\n" + "="*60)
    print("  PASO 2: Limpieza, APIs e integración")
    print("="*60)
    os.chdir(EMAUSOFT_PATH)
    from scripts import step_02_limpieza_carga
    step_02_limpieza_carga.run()
    print("✓ Limpieza completada")


def run_analisis():
    """Ejecuta el paso 3: Análisis de negocio"""
    print("\n" + "="*60)
    print("  PASO 3: Análisis de negocio (8 preguntas)")
    print("="*60)
    os.chdir(EMAUSOFT_PATH)
    from scripts import step_03_analisis
    step_03_analisis.run()
    print("✓ Análisis completado")


def run_sql():
    """Ejecuta el paso 4: SQL / PostgreSQL"""
    print("\n" + "="*60)
    print("  PASO 4: SQL / PostgreSQL")
    print("="*60)
    os.chdir(EMAUSOFT_PATH)
    from scripts import step_04_sql_pandas
    step_04_sql_pandas.run()
    print("✓ SQL completado")


# Definir tareas
tarea_eda = PythonOperator(
    task_id='eda_exploracion',
    python_callable=run_eda,
    dag=dag,
)

tarea_limpieza = PythonOperator(
    task_id='limpieza_carga',
    python_callable=run_limpieza,
    dag=dag,
)

tarea_analisis = PythonOperator(
    task_id='analisis_negocio',
    python_callable=run_analisis,
    dag=dag,
)

tarea_sql = PythonOperator(
    task_id='sql_pandas',
    python_callable=run_sql,
    dag=dag,
)

# Verificación final
tarea_verificacion = BashOperator(
    task_id='verificar_outputs',
    bash_command=f'echo "✓ Pipeline completado. Verifica los outputs en {EMAUSOFT_PATH}/outputs/"',
    dag=dag,
)

# Definir dependencias (orden de ejecución)
tarea_eda >> tarea_limpieza >> tarea_analisis >> tarea_sql >> tarea_verificacion
