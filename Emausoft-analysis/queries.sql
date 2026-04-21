-- ============================================================
-- queries.sql — Consultas de Negocio — Emausoft
-- ============================================================
-- Responde las 8 preguntas del dashboard usando SQL puro.
-- Compatible con PostgreSQL.
-- ============================================================


-- ── P1: Evolución de ventas en el tiempo ────────────────────
-- Ventas mensuales para detectar tendencia y estacionalidad
SELECT
    year_id                     AS anio,
    month_id                    AS mes,
    COUNT(*)                    AS transacciones,
    ROUND(SUM(sales)::numeric, 2)        AS ventas_total,
    ROUND(AVG(sales)::numeric, 2)        AS ticket_promedio
FROM fact_ventas
GROUP BY year_id, month_id
ORDER BY year_id, month_id;


-- ── P2: Países / regiones que generan más ingresos ──────────
SELECT
    country                     AS pais,
    continente,
    region,
    COUNT(*)                    AS transacciones,
    ROUND(SUM(sales)::numeric, 2)        AS ventas_total,
    ROUND(AVG(sales)::numeric, 2)        AS ticket_promedio
FROM fact_ventas
GROUP BY country, continente, region
ORDER BY ventas_total DESC;

-- Agrupado por continente
SELECT
    continente,
    COUNT(DISTINCT country)     AS paises,
    ROUND(SUM(sales)::numeric, 2)        AS ventas_total
FROM fact_ventas
WHERE continente IS NOT NULL
GROUP BY continente
ORDER BY ventas_total DESC;


-- ── P3: Productos con mejor desempeño ───────────────────────
SELECT
    dp.producto_id,
    dp.producto_nombre,
    dp.categoria,
    SUM(fv.quantityordered)     AS unidades_vendidas,
    ROUND(SUM(fv.sales)::numeric, 2)     AS ventas_total,
    ROUND(AVG(fv.priceeach)::numeric, 2) AS precio_promedio
FROM fact_ventas fv
JOIN dim_productos dp ON fv.producto_id = dp.producto_id
GROUP BY dp.producto_id, dp.producto_nombre, dp.categoria
ORDER BY ventas_total DESC;

-- Por línea de producto
SELECT
    dp.categoria,
    COUNT(DISTINCT dp.producto_id) AS num_productos,
    SUM(fv.quantityordered)        AS unidades,
    ROUND(SUM(fv.sales)::numeric, 2)        AS ventas_total
FROM fact_ventas fv
JOIN dim_productos dp ON fv.producto_id = dp.producto_id
GROUP BY dp.categoria
ORDER BY ventas_total DESC;


-- ── P4: Regiones con bajo rendimiento ────────────────────────
-- Países en el cuartil inferior (aproximado con HAVING)
WITH ventas_pais AS (
    SELECT
        country,
        continente,
        ROUND(SUM(sales)::numeric, 2) AS ventas_total,
        COUNT(*)             AS transacciones
    FROM fact_ventas
    GROUP BY country, continente
),
stats AS (
    SELECT AVG(ventas_total) AS promedio_global
    FROM ventas_pais
)
SELECT
    vp.country,
    vp.continente,
    vp.ventas_total,
    vp.transacciones,
    ROUND((vp.ventas_total / s.promedio_global * 100)::numeric, 1) AS pct_del_promedio
FROM ventas_pais vp, stats s
WHERE vp.ventas_total < s.promedio_global * 0.5
ORDER BY vp.ventas_total ASC;


-- ── P5: Productos con menor impacto ─────────────────────────
SELECT
    dp.producto_nombre,
    dp.categoria,
    SUM(fv.quantityordered)  AS unidades,
    ROUND(SUM(fv.sales)::numeric, 2)  AS ventas_total
FROM fact_ventas fv
JOIN dim_productos dp ON fv.producto_id = dp.producto_id
GROUP BY dp.producto_nombre, dp.categoria
ORDER BY ventas_total ASC
LIMIT 10;


-- ── P6: Tipo de clientes que generan mayor valor ─────────────
-- Valor total y ticket promedio por cliente
SELECT
    dc.cliente_id,
    dc.nombre,
    dc.ciudad,
    dc.pais,
    COUNT(*)                     AS transacciones,
    ROUND(SUM(fv.sales)::numeric, 2)      AS ventas_total,
    ROUND(AVG(fv.sales)::numeric, 2)      AS ticket_promedio,
    -- Segmentación manual (equivalente a percentil 33/66)
    CASE
        WHEN SUM(fv.sales) >= (
            SELECT PERCENTILE_CONT(0.66) WITHIN GROUP (ORDER BY sub.total)
            FROM (SELECT SUM(sales) AS total FROM fact_ventas GROUP BY cliente_id) sub
        ) THEN 'Alto'
        WHEN SUM(fv.sales) >= (
            SELECT PERCENTILE_CONT(0.33) WITHIN GROUP (ORDER BY sub.total)
            FROM (SELECT SUM(sales) AS total FROM fact_ventas GROUP BY cliente_id) sub
        ) THEN 'Medio'
        ELSE 'Bajo'
    END AS segmento
FROM fact_ventas fv
JOIN dim_clientes dc ON fv.cliente_id = dc.cliente_id
GROUP BY dc.cliente_id, dc.nombre, dc.ciudad, dc.pais
ORDER BY ventas_total DESC;

-- Nota: PERCENTILE_CONT requiere PostgreSQL.


-- ── P7: Relación ubicación ↔ comportamiento de compra ────────
SELECT
    country,
    continente,
    ROUND(SUM(sales)::numeric, 2)        AS ventas_total,
    ROUND(AVG(sales)::numeric, 2)        AS ticket_promedio,
    ROUND(AVG(quantityordered)::numeric, 1) AS qty_promedio,
    COUNT(CASE WHEN dealsize = 'Large' THEN 1 END) * 100.0
        / COUNT(*)              AS pct_deals_grandes
FROM fact_ventas
GROUP BY country, continente
ORDER BY ventas_total DESC;


-- ── P8: Estacionalidad (soporte a recomendaciones) ───────────
-- Ventas por trimestre a lo largo de los años
SELECT
    year_id,
    qtr_id,
    COUNT(*)             AS transacciones,
    ROUND(SUM(sales)::numeric, 2) AS ventas_total
FROM fact_ventas
GROUP BY year_id, qtr_id
ORDER BY year_id, qtr_id;
