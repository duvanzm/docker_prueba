"""Análisis de negocio para las 8 preguntas."""

import os
import pandas as pd

OUT  = os.path.join(os.path.dirname(os.path.dirname(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)


def _load() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    v = pd.read_csv(os.path.join(OUT, "ventas_integradas.csv"), parse_dates=["orderdate"])
    c = pd.read_csv(os.path.join(OUT, "df_clientes_limpios.csv"))
    p = pd.read_csv(os.path.join(OUT, "df_productos_limpios.csv"))
    return v, c, p


# P1: Evolución de ventas

def evolucion_ventas(df: pd.DataFrame) -> pd.DataFrame:
    """Ventas mensuales."""
    df = df.copy()
    df["periodo"] = df["orderdate"].dt.to_period("M")
    evol = (
        df.groupby("periodo")
        .agg(transacciones=("ordernumber", "count"), ventas_total=("sales", "sum"))
        .reset_index()
    )
    evol["periodo"] = evol["periodo"].astype(str)
    evol["ventas_total"] = evol["ventas_total"].round(2)
    return evol


# P2: Ingresos por país

def ingresos_por_pais(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["country", "continente", "region"])
        .agg(ventas_total=("sales", "sum"), transacciones=("ordernumber", "count"))
        .reset_index()
        .sort_values("ventas_total", ascending=False)
        .round(2)
    )


def ingresos_por_region(df: pd.DataFrame) -> pd.DataFrame:
    """Ingresos por continente."""
    df_clean = df.dropna(subset=["continente"])
    return (
        df_clean.groupby("continente")
        .agg(ventas_total=("sales", "sum"), paises=("country", "nunique"))
        .reset_index()
        .sort_values("ventas_total", ascending=False)
        .round(2)
    )


# P3: Productos

def top_productos(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return (
        df.groupby(["producto_id", "productcode", "productline"])
        .agg(
            unidades=("quantityordered", "sum"),
            ventas_total=("sales", "sum"),
            precio_prom=("priceeach", "mean"),
        )
        .reset_index()
        .sort_values("ventas_total", ascending=False)
        .head(n)
        .round(2)
    )


def ventas_por_linea(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("productline")
        .agg(ventas_total=("sales", "sum"), productos=("productcode", "nunique"))
        .reset_index()
        .sort_values("ventas_total", ascending=False)
        .round(2)
    )


# P4: Regiones con bajo rendimiento

def regiones_bajo_rendimiento(df: pd.DataFrame, percentil: float = 0.25) -> pd.DataFrame:
    """Regiones en el cuartil inferior."""
    df_clean = df.dropna(subset=["country", "continente"])
    por_region = ingresos_por_pais(df_clean)
    umbral = por_region["ventas_total"].quantile(percentil)
    return por_region[por_region["ventas_total"] <= umbral]


# P5: Productos con menor impacto

def productos_bajo_impacto(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return (
        df.groupby(["producto_id", "productcode", "productline"])
        .agg(
            unidades=("quantityordered", "sum"),
            ventas_total=("sales", "sum"),
        )
        .reset_index()
        .sort_values("ventas_total")
        .head(n)
        .round(2)
    )


# P6: Clientes de mayor valor

def valor_por_cliente(
    df_ventas: pd.DataFrame,
    df_clientes: pd.DataFrame,
) -> pd.DataFrame:
    """Calcula valor por cliente."""
    por_cliente = (
        df_ventas.groupby("cliente_id")
        .agg(
            ventas_total=("sales", "sum"),
            transacciones=("ordernumber", "count"),
            ticket_promedio=("sales", "mean"),
        )
        .reset_index()
    )

    por_cliente = por_cliente.merge(df_clientes, on="cliente_id", how="left")

    p33 = por_cliente["ventas_total"].quantile(0.33)
    p66 = por_cliente["ventas_total"].quantile(0.66)

    def segmentar(v):
        if v >= p66:
            return "Alto"
        elif v >= p33:
            return "Medio"
        return "Bajo"

    por_cliente["segmento"] = por_cliente["ventas_total"].apply(segmentar)
    return por_cliente.sort_values("ventas_total", ascending=False).round(2)


def resumen_segmentos(df_clientes_valor: pd.DataFrame) -> pd.DataFrame:
    return (
        df_clientes_valor.groupby("segmento")
        .agg(
            clientes=("cliente_id", "count"),
            ventas_total=("ventas_total", "sum"),
            ticket_promedio=("ticket_promedio", "mean"),
        )
        .reset_index()
        .round(2)
    )


# P7: Ubicación vs compra

def ubicacion_vs_compra(df: pd.DataFrame) -> pd.DataFrame:
    """Resume compra por país."""
    df_clean = df.dropna(subset=["country", "continente"])
    return (
        df_clean.groupby(["country", "continente"])
        .agg(
            ventas_total=("sales", "sum"),
            ticket_prom=("sales", "mean"),
            qty_prom=("quantityordered", "mean"),
            deal_grande_pct=("dealsize", lambda x: (x == "Large").mean() * 100),
        )
        .reset_index()
        .sort_values("ventas_total", ascending=False)
        .round(2)
    )


# P8: Recomendaciones

RECOMENDACIONES = """
RECOMENDACIONES ESTRATÉGICAS PARA EMAUSOFT
==========================================

1. FOCO EN MERCADOS DE ALTO VALOR
   → EE.UU. y Europa concentran >80% de ventas. Fortalecer presencia con
     programas de fidelización y soporte prioritario en esos mercados.

2. EXPANSIÓN EN OCEANIA Y ASIA
   → Australia y Japón muestran ticket promedio alto pero bajo volumen.
     Son candidatos ideales para campañas de activación.

3. OPTIMIZACIÓN DE PORTAFOLIO
   → Classic Cars y Vintage Cars son las líneas top. Ampliar catálogo
     en esas categorías y revisar si Ships/Trains justifican inversión.

4. RECUPERACIÓN DE CLIENTES DE BAJO VALOR
   → El segmento "Bajo" representa clientes con potencial. Implementar
     upsell con bundles o descuentos por volumen.

5. ESTACIONALIDAD
   → Picos en Q4 (nov-dic). Planificar inventario y campañas de ventas
     anticipadas para los meses previos.

6. CLIENTES DE ALTO VALOR → TRATO PREFERENCIAL
   → Identificados ~34 clientes "Alto". Asignar account managers
     dedicados para reducir churn y aumentar LTV.
"""


# MAIN

def run():
    print("\n" + "="*60)
    print("ANÁLISIS DE NEGOCIO — Emausoft")
    print("="*60)

    df_v, df_c, df_p = _load()

    print("\n[P1] Evolución de ventas:")
    evol = evolucion_ventas(df_v)
    print(evol.tail(6).to_string(index=False))
    evol.to_csv(os.path.join(OUT, "ventas_evolucion_temporal.csv"), index=False)

    print("\n[P2] Ingresos por país (top 5):")
    pais = ingresos_por_pais(df_v)
    print(pais.head(5).to_string(index=False))
    pais.to_csv(os.path.join(OUT, "ingresos_por_pais.csv"), index=False)
    ingresos_por_region(df_v).to_csv(os.path.join(OUT, "ingresos_por_region.csv"), index=False)

    print("\n[P3] Top productos:")
    tp = top_productos(df_v)
    print(tp[["productcode","productline","ventas_total","unidades"]].head(5).to_string(index=False))
    tp.to_csv(os.path.join(OUT, "productos_mejor_desempeno.csv"), index=False)
    ventas_por_linea(df_v).to_csv(os.path.join(OUT, "ventas_por_linea_producto.csv"), index=False)

    print("\n[P4] Regiones bajo rendimiento:")
    bajo = regiones_bajo_rendimiento(df_v)
    print(bajo.to_string(index=False))
    bajo.to_csv(os.path.join(OUT, "regiones_bajo_rendimiento.csv"), index=False)

    print("\n[P5] Productos bajo impacto:")
    bi = productos_bajo_impacto(df_v)
    print(bi[["productcode","productline","ventas_total"]].to_string(index=False))
    bi.to_csv(os.path.join(OUT, "productos_menor_impacto.csv"), index=False)

    print("\n[P6] Segmentos de clientes:")
    vc = valor_por_cliente(df_v, df_c)
    seg = resumen_segmentos(vc)
    print(seg.to_string(index=False))
    vc.to_csv(os.path.join(OUT, "clientes_mayor_valor.csv"), index=False)
    seg.to_csv(os.path.join(OUT, "segmentacion_clientes_valor.csv"), index=False)

    print("\n[P7] Ubicación vs comportamiento de compra:")
    ub = ubicacion_vs_compra(df_v)
    print(ub.head(5).to_string(index=False))
    ub.to_csv(os.path.join(OUT, "ubicacion_y_comportamiento_compra.csv"), index=False)

    print("\n[P8] Recomendaciones:")
    print(RECOMENDACIONES)
    print("Todos los análisis guardados en /outputs/")
    return evol, pais, tp, vc


if __name__ == "__main__":
    run()
