"""Carga a PostgreSQL y ejecuta consultas analíticas."""

import os
from urllib.parse import quote_plus

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.exc import OperationalError

BASE = os.path.dirname(os.path.dirname(__file__))
OUT  = os.path.join(BASE, "outputs")
os.makedirs(OUT, exist_ok=True)


def _load_env(path: str) -> None:
    """Carga variables desde .env."""
    if not os.path.exists(path):
        return

    with open(path, encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def _normalize_database_url(url: str) -> str:
    """Normaliza la URL de conexión."""
    if url.startswith("postgres://"):
        return "postgresql+psycopg2://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg2://" + url[len("postgresql://"):]
    return url


def _build_database_url() -> str:
    """Construye la URL de conexión."""
    _load_env(os.path.join(BASE, ".env"))

    raw_url = os.getenv("DATABASE_URL", "").strip()
    if raw_url and "username:password@host:port/database" not in raw_url:
        return _normalize_database_url(raw_url)

    db_host = os.getenv("DB_HOST", "").strip()
    db_port = os.getenv("DB_PORT", "5432").strip()
    db_user = os.getenv("DB_USER", "").strip()
    db_password = os.getenv("DB_PASSWORD", "").strip()
    db_name = os.getenv("DB_NAME", "").strip()

    placeholders = {"", "your-host", "your-user", "your-password", "your-database"}
    if {db_host, db_user, db_password, db_name} & placeholders:
        raise RuntimeError(
            "No se encontró una conexión válida a PostgreSQL. "
            "Define DATABASE_URL o completa DB_HOST, DB_USER, DB_PASSWORD y DB_NAME en .env."
        )

    user = quote_plus(db_user)
    password = quote_plus(db_password)
    name = quote_plus(db_name)
    return f"postgresql+psycopg2://{user}:{password}@{db_host}:{db_port}/{name}"


def _get_engine() -> Engine:
    database_url = _build_database_url()
    return create_engine(database_url, future=True)


# ─────────────────────────────────────────────────────────────────────────────
# 1. Cargar datos en PostgreSQL
# ─────────────────────────────────────────────────────────────────────────────

def cargar_postgres() -> Engine:
    """Crea la conexión y carga las tablas."""
    engine = _get_engine()
    ventas   = pd.read_csv(os.path.join(OUT, "ventas_integradas.csv"), parse_dates=["orderdate"])
    clientes = pd.read_csv(os.path.join(OUT, "df_clientes_limpios.csv"))
    productos = pd.read_csv(os.path.join(OUT, "df_productos_limpios.csv"))
    regiones  = pd.read_csv(os.path.join(OUT, "df_regiones_limpios.csv"))

    try:
        with engine.begin() as conn:
            ventas.to_sql("fact_ventas", conn, if_exists="replace", index=False)

            clientes.to_sql("dim_clientes", conn, if_exists="replace", index=False)
            productos.to_sql("dim_productos", conn, if_exists="replace", index=False)
            regiones[["pais_nombre", "region", "subregion", "continente"]].drop_duplicates()\
                .to_sql("dim_geografia", conn, if_exists="replace", index=False)
    except OperationalError as e:
        print(f"No se pudo conectar a PostgreSQL: {e}")
        return None

    print("Tablas creadas en PostgreSQL")
    print("   Tablas: fact_ventas, dim_clientes, dim_productos, dim_geografia")
    return engine


# ─────────────────────────────────────────────────────────────────────────────
# 2. Consultas SQL
# ─────────────────────────────────────────────────────────────────────────────

QUERIES = {
    "Ventas por año": """
        SELECT year_id AS anio,
               COUNT(*)        AS transacciones,
               ROUND(SUM(sales)::numeric, 2) AS ventas_total,
               ROUND(AVG(sales)::numeric, 2) AS ticket_prom
        FROM fact_ventas
        GROUP BY year_id
        ORDER BY year_id
    """,

    "Top 5 países por ingresos": """
        SELECT country,
               ROUND(SUM(sales)::numeric, 2) AS ventas_total,
               COUNT(*)            AS transacciones
        FROM fact_ventas
        GROUP BY country
        ORDER BY ventas_total DESC
        LIMIT 5
    """,

    "Ventas por línea de producto": """
        SELECT dp.categoria,
               COUNT(*)              AS transacciones,
               ROUND(SUM(fv.sales)::numeric, 2) AS ventas_total
        FROM fact_ventas fv
        JOIN dim_productos dp ON fv.producto_id = dp.producto_id
        GROUP BY dp.categoria
        ORDER BY ventas_total DESC
    """,

    "Segmento de clientes con mayor valor": """
        SELECT dc.cliente_id,
               dc.nombre,
               dc.pais,
               ROUND(SUM(fv.sales)::numeric, 2)  AS ventas_total,
               COUNT(*)                AS transacciones
        FROM fact_ventas fv
        JOIN dim_clientes dc ON fv.cliente_id = dc.cliente_id
        GROUP BY dc.cliente_id, dc.nombre, dc.pais
        ORDER BY ventas_total DESC
        LIMIT 10
    """,

    "Deal size por continente": """
        SELECT g.continente,
               fv.dealsize,
               COUNT(*)              AS transacciones,
               ROUND(SUM(fv.sales)::numeric, 2) AS ventas_total
        FROM fact_ventas fv
        JOIN dim_geografia g ON fv.country = g.pais_nombre
        WHERE g.continente IS NOT NULL
        GROUP BY g.continente, fv.dealsize
        ORDER BY g.continente, ventas_total DESC
    """,

    "Productos con menor impacto": """
        SELECT dp.producto_nombre,
               dp.categoria,
               ROUND(SUM(fv.sales)::numeric, 2)  AS ventas_total,
               SUM(fv.quantityordered) AS unidades
        FROM fact_ventas fv
        JOIN dim_productos dp ON fv.producto_id = dp.producto_id
        GROUP BY dp.producto_nombre, dp.categoria
        ORDER BY ventas_total ASC
        LIMIT 10
    """,
}


def ejecutar_queries(conn) -> None:
    """Ejecuta las consultas definidas."""
    print("\n" + "="*60)
    print("CONSULTAS SQL — Emausoft")
    print("="*60)

    errores = 0
    for nombre, sql in QUERIES.items():
        print(f"\n── {nombre} ──")
        try:
            df = pd.read_sql_query(sql, conn)
            print(df.to_string(index=False))
            safe_name = nombre.lower().replace(" ", "_").replace("/", "_")
            df.to_csv(os.path.join(OUT, f"sql_{safe_name}.csv"), index=False)
        except Exception as e:
            errores += 1
            print(f"  Error: {e}")

    if errores:
        raise RuntimeError(f"Se encontraron errores en {errores} consultas SQL.")


# MAIN

def run():
    conn = cargar_postgres()
    if conn is None:
        print("SQL / PostgreSQL omitido por falta de conexión.")
        return
    ejecutar_queries(conn)
    conn.dispose()
    print("\nConsultas SQL completadas.")


if __name__ == "__main__":
    run()
