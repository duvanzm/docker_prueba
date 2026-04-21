"""Limpia, integra y exporta las fuentes del modelo."""

import json
import os
import random

import pandas as pd
import requests

# Rutas
BASE = os.path.dirname(os.path.dirname(__file__))
DATA = os.path.join(BASE, "data")
OUT  = os.path.join(BASE, "outputs")
os.makedirs(OUT, exist_ok=True)

random.seed(42)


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


_load_env(os.path.join(BASE, ".env"))

API_URL_CLIENTES = os.getenv("API_URL_CLIENTES", "https://randomuser.me/api/?results=100").strip()
API_URL_REGIONES = os.getenv("API_URL_REGIONES", "https://restcountries.com/v3.1/all").strip()

COUNTRY_MAP = {
    "USA": "United States",
    "US": "United States",
    "UK": "United Kingdom",
    "GB": "United Kingdom",
    "Great Britain": "United Kingdom",
    "Eire": "Ireland",
    "Republic of Ireland": "Ireland",
}

COUNTRY_GEO_FALLBACK = {
    "United States": {
        "cca2": "US",
        "region": "Americas",
        "subregion": "Northern America",
        "continente": "North America",
        "latlng": [38.0, -97.0],
    },
    "France": {
        "cca2": "FR",
        "region": "Europe",
        "subregion": "Western Europe",
        "continente": "Europe",
        "latlng": [46.0, 2.0],
    },
    "Spain": {
        "cca2": "ES",
        "region": "Europe",
        "subregion": "Southern Europe",
        "continente": "Europe",
        "latlng": [40.0, -4.0],
    },
    "Australia": {
        "cca2": "AU",
        "region": "Oceania",
        "subregion": "Australia and New Zealand",
        "continente": "Oceania",
        "latlng": [-27.0, 133.0],
    },
    "United Kingdom": {
        "cca2": "GB",
        "region": "Europe",
        "subregion": "Northern Europe",
        "continente": "Europe",
        "latlng": [54.0, -2.0],
    },
    "Italy": {
        "cca2": "IT",
        "region": "Europe",
        "subregion": "Southern Europe",
        "continente": "Europe",
        "latlng": [42.0, 12.0],
    },
    "Finland": {
        "cca2": "FI",
        "region": "Europe",
        "subregion": "Northern Europe",
        "continente": "Europe",
        "latlng": [64.0, 26.0],
    },
    "Norway": {
        "cca2": "NO",
        "region": "Europe",
        "subregion": "Northern Europe",
        "continente": "Europe",
        "latlng": [62.0, 10.0],
    },
    "Denmark": {
        "cca2": "DK",
        "region": "Europe",
        "subregion": "Northern Europe",
        "continente": "Europe",
        "latlng": [56.0, 10.0],
    },
    "Germany": {
        "cca2": "DE",
        "region": "Europe",
        "subregion": "Western Europe",
        "continente": "Europe",
        "latlng": [51.0, 9.0],
    },
    "Sweden": {
        "cca2": "SE",
        "region": "Europe",
        "subregion": "Northern Europe",
        "continente": "Europe",
        "latlng": [62.0, 15.0],
    },
    "Belgium": {
        "cca2": "BE",
        "region": "Europe",
        "subregion": "Western Europe",
        "continente": "Europe",
        "latlng": [50.8333, 4.0],
    },
    "Switzerland": {
        "cca2": "CH",
        "region": "Europe",
        "subregion": "Western Europe",
        "continente": "Europe",
        "latlng": [47.0, 8.0],
    },
    "Japan": {
        "cca2": "JP",
        "region": "Asia",
        "subregion": "Eastern Asia",
        "continente": "Asia",
        "latlng": [36.0, 138.0],
    },
    "Singapore": {
        "cca2": "SG",
        "region": "Asia",
        "subregion": "South-Eastern Asia",
        "continente": "Asia",
        "latlng": [1.3667, 103.8],
    },
    "Ireland": {
        "cca2": "IE",
        "region": "Europe",
        "subregion": "Northern Europe",
        "continente": "Europe",
        "latlng": [53.0, -8.0],
    },
}

# 1. Ventas

def limpiar_ventas() -> tuple[pd.DataFrame, dict]:
    """Limpia el CSV de ventas y crea producto_id."""
    path = os.path.join(DATA, "sales_data_sample.csv")
    df = pd.read_csv(path, encoding="latin-1")

    print(f"  Ventas raw: {df.shape[0]:,} filas")

    COLS = [
        "ORDERNUMBER", "ORDERDATE", "PRODUCTCODE", "PRODUCTLINE",
        "QUANTITYORDERED", "PRICEEACH", "SALES",
        "COUNTRY", "CITY", "STATUS", "DEALSIZE",
        "YEAR_ID", "MONTH_ID", "QTR_ID",
    ]
    df = df[[c for c in COLS if c in df.columns]].copy()

    df.columns = [c.lower() for c in df.columns]

    df["orderdate"] = pd.to_datetime(df["orderdate"], format="%m/%d/%Y %H:%M", errors="coerce")

    antes = len(df)
    df.drop_duplicates(inplace=True)
    print(f"  Duplicados eliminados: {antes - len(df)}")

    nulos = df.isnull().sum()
    if nulos.any():
        print("  Nulos encontrados:\n", nulos[nulos > 0].to_string())
        df.dropna(subset=["orderdate", "sales"], inplace=True)
    else:
        print("  Sin nulos en columnas clave")

    df["revenue"] = (df["quantityordered"] * df["priceeach"]).round(2)

    df["country"] = df["country"].replace(COUNTRY_MAP)

    unique_products = df["productcode"].unique()
    product_id_map = {code: i + 1 for i, code in enumerate(sorted(unique_products))}
    df["producto_id"] = df["productcode"].map(product_id_map)

    print(f"  Ventas limpias: {df.shape[0]:,} filas | {df['producto_id'].nunique()} productos únicos")
    return df, product_id_map


# 2. Clientes

def consumir_clientes() -> pd.DataFrame:
    """Carga clientes desde API o mock."""
    MOCK    = os.path.join(DATA, "randomuser_response.json")

    try:
        resp = requests.get(API_URL_CLIENTES, timeout=8)
        resp.raise_for_status()
        data = resp.json()
        print("  Clientes obtenidos desde API")
    except Exception as e:
        print(f"  API no disponible ({e}), usando mock local")
        with open(MOCK) as f:
            data = json.load(f)

    records = []
    for i, user in enumerate(data["results"], start=1):
        location = user.get("location", {})
        records.append({
            "cliente_id": i,
            "nombre":     f"{user.get('name', {}).get('first', '')} {user.get('name', {}).get('last', '')}".strip(),
            "ciudad":     location.get("city", ""),
            "pais":       location.get("country", ""),
        })

    df = pd.DataFrame(records)
    print(f"  Clientes generados: {len(df)}")
    return df


# 3. Regiones

def consumir_regiones() -> pd.DataFrame:
    """Carga regiones desde API o mock."""
    MOCK    = os.path.join(DATA, "restcountries_response.json")

    try:
        resp = requests.get(API_URL_REGIONES, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        print("  Regiones obtenidas desde API")
    except Exception as e:
        print(f"  API no disponible ({e}), usando mock local")
        with open(MOCK) as f:
            data = json.load(f)

    records = []
    for c in data:
        try:
            country_name = c.get("name", {}).get("common", "")
            fallback = COUNTRY_GEO_FALLBACK.get(country_name, {})
            records.append({
                "pais_nombre":  country_name,
                "pais_iso2":    c.get("cca2", fallback.get("cca2", "")),
                "region":       c.get("region", fallback.get("region", "")),
                "subregion":    c.get("subregion", fallback.get("subregion", "")),
                "continente":   (c.get("continents", [fallback.get("continente", "")]) or [""])[0],
                "latlng":       c.get("latlng", fallback.get("latlng", [])),
            })
        except (KeyError, IndexError):
            continue

    df = pd.DataFrame(records)
    print(f"  Países cargados: {len(df)}")
    return df


# 4. Productos

def construir_productos(df_ventas: pd.DataFrame, product_id_map: dict) -> pd.DataFrame:
    """Construye el catálogo de productos."""
    df_prod = (
        df_ventas[["producto_id", "productcode", "productline"]]
        .drop_duplicates(subset=["producto_id"])
        .rename(columns={
            "productcode":  "producto_nombre",
            "productline":  "categoria",
        })
        .assign(descripcion=lambda d: d["producto_nombre"] + " - " + d["categoria"])
        [["producto_id", "producto_nombre", "descripcion", "categoria"]]
        .sort_values("producto_id")
        .reset_index(drop=True)
    )
    print(f"  Productos construidos: {len(df_prod)}")
    return df_prod


# 5. Integración

def integrar(
    df_ventas: pd.DataFrame,
    df_clientes: pd.DataFrame,
    df_regiones: pd.DataFrame,
) -> pd.DataFrame:
    """Une ventas, clientes y regiones."""
    client_groups = {
        pais: grp["cliente_id"].tolist()
        for pais, grp in df_clientes.groupby(df_clientes["pais"].fillna(""))
    }
    client_ids = df_clientes["cliente_id"].tolist()
    df_ventas = df_ventas.copy()
    df_ventas["cliente_id"] = [
        random.choice(client_groups.get(country, client_ids)) if client_ids else None
        for country in df_ventas["country"]
    ]

    df_geo = df_regiones[["pais_nombre", "region", "subregion", "continente", "latlng"]].copy()

    df_ventas_geo = df_ventas.merge(
        df_geo,
        left_on="country",
        right_on="pais_nombre",
        how="left",
    ).drop(columns=["pais_nombre"])

    sin_geo = df_ventas_geo["region"].isnull().sum()
    if sin_geo:
        print(f"  {sin_geo} filas sin match geográfico - se conservan con NaN")

    print(f"  Dataset integrado: {df_ventas_geo.shape[0]:,} filas × {df_ventas_geo.shape[1]} columnas")
    return df_ventas_geo


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def run():
    print("\n" + "="*60)
    print("LIMPIEZA Y CARGA — Emausoft")
    print("="*60)

    print("\n[1/4] Limpiando ventas...")
    df_ventas, product_id_map = limpiar_ventas()

    print("\n[2/4] Consumiendo API de clientes...")
    df_clientes = consumir_clientes()

    print("\n[3/4] Consumiendo API de regiones...")
    df_regiones = consumir_regiones()

    print("\n[4/4] Construyendo productos e integrando...")
    df_productos = construir_productos(df_ventas, product_id_map)
    df_final     = integrar(df_ventas, df_clientes, df_regiones)

    df_final.to_csv(os.path.join(OUT, "ventas_integradas.csv"), index=False)
    df_clientes.to_csv(os.path.join(OUT, "df_clientes_limpios.csv"), index=False)
    df_regiones.to_csv(os.path.join(OUT, "df_regiones_limpios.csv"), index=False)
    df_productos.to_csv(os.path.join(OUT, "df_productos_limpios.csv"), index=False)

    print("\nArchivos guardados en /outputs/")
    print("   → ventas_integradas.csv")
    print("   → df_clientes_limpios.csv")
    print("   → df_regiones_limpios.csv")
    print("   → df_productos_limpios.csv")

    return df_final, df_clientes, df_regiones, df_productos


if __name__ == "__main__":
    run()
