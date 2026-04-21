"""EDA del dataset de ventas."""

import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/sales_data_sample.csv")


def load_data(path: str) -> pd.DataFrame:
    """Carga el CSV de ventas."""
    try:
        df = pd.read_csv(path, encoding="latin-1")
        print(f"Dataset cargado: {df.shape[0]:,} filas x {df.shape[1]} columnas")
        return df
    except FileNotFoundError:
        raise FileNotFoundError(
            f"No se encontró el archivo en '{path}'.\n"
            "Descarga sales_data_sample.csv desde:\n"
            "https://www.kaggle.com/datasets/kyanyoga/sample-sales-data\n"
            "y colócalo en la carpeta /data/"
        )


def estructura(df: pd.DataFrame) -> None:
    """Muestra estructura."""
    print("\n" + "=" * 60)
    print("1. ESTRUCTURA DEL DATASET")
    print("=" * 60)
    print(f"  Filas     : {df.shape[0]:,}")
    print(f"  Columnas  : {df.shape[1]}")
    print("\n  Columnas y tipos:")
    for col, dtype in df.dtypes.items():
        print(f"    {col:<25} {str(dtype):<12}")


def calidad(df: pd.DataFrame) -> None:
    """Revisa calidad básica."""
    print("\n" + "=" * 60)
    print("2. CALIDAD DE DATOS")
    print("=" * 60)

    nulos = df.isnull().sum()
    nulos_pct = (nulos / len(df) * 100).round(2)
    nulos_df = pd.DataFrame({"nulos": nulos, "pct": nulos_pct})
    nulos_df = nulos_df[nulos_df["nulos"] > 0]
    if nulos_df.empty:
        print("  Sin valores nulos.")
    else:
        print("  Columnas con nulos:")
        print(nulos_df.to_string())

    dups = df.duplicated().sum()
    print(f"\n  Filas duplicadas exactas: {dups}")

    print("\n  Columnas de fecha (verificar formato):")
    date_cols = [c for c in df.columns if "DATE" in c.upper()]
    for col in date_cols:
        print(f"    {col}: sample → {df[col].iloc[0]}")

    cat_cols = ["STATUS", "PRODUCTLINE", "DEALSIZE", "COUNTRY"]
    print("\n  Valores únicos por columna categórica:")
    for col in cat_cols:
        if col in df.columns:
            vals = df[col].unique()
            print(f"    {col}: {list(vals)}")


def distribucion(df: pd.DataFrame) -> None:
    """Muestra estadísticos."""
    print("\n" + "=" * 60)
    print("3. DISTRIBUCIÓN DE VARIABLES NUMÉRICAS")
    print("=" * 60)
    num_cols = ["QUANTITYORDERED", "PRICEEACH", "SALES", "MSRP"]
    existing = [c for c in num_cols if c in df.columns]
    print(df[existing].describe().round(2).to_string())


def ventas_por_dimension(df: pd.DataFrame) -> None:
    """Resume ventas por dimensión."""
    print("\n" + "=" * 60)
    print("4. VENTAS POR DIMENSIÓN CLAVE")
    print("=" * 60)

    if "YEAR_ID" in df.columns and "SALES" in df.columns:
        print("\n  Por año:")
        print(df.groupby("YEAR_ID")["SALES"].agg(["count", "sum", "mean"])
              .rename(columns={"count": "órdenes", "sum": "ventas_total", "mean": "promedio"})
              .round(2).to_string())

    if "COUNTRY" in df.columns:
        print("\n  Top 5 países por ventas:")
        print(df.groupby("COUNTRY")["SALES"].sum().sort_values(ascending=False)
              .head(5).round(2).to_string())

    if "PRODUCTLINE" in df.columns:
        print("\n  Por línea de producto:")
        print(df.groupby("PRODUCTLINE")["SALES"].agg(["count", "sum"])
              .rename(columns={"count": "transacciones", "sum": "ventas_total"})
              .sort_values("ventas_total", ascending=False).round(2).to_string())


def run():
    df = load_data(DATA_PATH)
    estructura(df)
    calidad(df)
    distribucion(df)
    ventas_por_dimension(df)
    print("\nEDA completado.\n")
    return df


if __name__ == "__main__":
    run()
