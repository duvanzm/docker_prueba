"""Orquesta el pipeline analítico."""

import argparse
import importlib
import sys
import os
import time

sys.path.insert(0, os.path.dirname(__file__))

STEPS = {
    1: ("01_eda",            "EDA — Exploración de datos"),
    2: ("02_limpieza_carga", "Limpieza, APIs e integración"),
    3: ("03_analisis",       "Análisis de negocio (8 preguntas)"),
    4: ("04_sql_pandas",     "SQL / PostgreSQL"),
}


def run_step(module_name: str, label: str) -> None:
    print(f"\n{'='*60}")
    print(f"  >  {label}")
    print(f"{'='*60}")
    t0 = time.time()
    mod = importlib.import_module(f"scripts.{module_name}")
    mod.run()
    elapsed = time.time() - t0
    print(f"\n  Completado en {elapsed:.1f}s")


def main():
    parser = argparse.ArgumentParser(description="Pipeline Emausoft")
    parser.add_argument(
        "--step", type=int, choices=STEPS.keys(),
        help="Ejecutar solo un paso (1-4). Sin argumento = pipeline completo."
    )
    args = parser.parse_args()

    print("\n" + "="*60)
    print("  PIPELINE ANALÍTICO — EMAUSOFT")
    print("="*60)

    if args.step:
        name, label = STEPS[args.step]
        run_step(name, label)
    else:
        for step_num, (name, label) in STEPS.items():
            run_step(name, label)

    print("\n" + "="*60)
    print("  PIPELINE FINALIZADO")
    print("  Revisa la carpeta /outputs/ para ver todos los resultados")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
