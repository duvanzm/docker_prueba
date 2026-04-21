-- ============================================================
-- schema.sql — Modelo Estrella Emausoft
-- ============================================================
-- Estructura: 1 tabla de hechos + 3 dimensiones
--
--   fact_ventas
--     ├── dim_productos  (producto_id)
--     ├── dim_clientes   (cliente_id)
--     └── dim_geografia  (country → pais_nombre)
--
-- Nota: el schema está pensado para PostgreSQL.
--       Las FK se definen explícitamente y se pueden validar al crear tablas.
-- ============================================================

-- ── Dimensión Productos ──────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_productos (
    producto_id     INTEGER PRIMARY KEY,
    producto_nombre TEXT    NOT NULL,
    categoria       TEXT
);

-- ── Dimensión Clientes ───────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_clientes (
    cliente_id  INTEGER PRIMARY KEY,
    nombre      TEXT NOT NULL,
    ciudad      TEXT,
    pais        TEXT            -- Código ISO-2 del cliente
);

-- ── Dimensión Geografía ──────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_geografia (
    pais_nombre TEXT PRIMARY KEY,
    region      TEXT,
    subregion   TEXT,
    continente  TEXT
);

-- ── Tabla de Hechos ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS fact_ventas (
    id              BIGSERIAL PRIMARY KEY,
    ordernumber     INTEGER,
    orderdate       TIMESTAMP,
    year_id         INTEGER,
    month_id        INTEGER,
    qtr_id          INTEGER,

    -- FK → dim_productos
    producto_id     INTEGER REFERENCES dim_productos(producto_id),
    productcode     TEXT,
    productline     TEXT,

    -- Métricas
    quantityordered INTEGER,
    priceeach       REAL,
    sales           REAL,
    revenue         REAL,       -- quantityordered * priceeach (derivada)
    status          TEXT,
    dealsize        TEXT,

    -- Geografía de la venta
    country         TEXT REFERENCES dim_geografia(pais_nombre),
    city            TEXT,
    continente      TEXT,
    region          TEXT,

    -- FK → dim_clientes (asignación lógica)
    cliente_id      INTEGER REFERENCES dim_clientes(cliente_id)
);

-- ── Índices para consultas frecuentes ───────────────────────
CREATE INDEX IF NOT EXISTS idx_ventas_fecha     ON fact_ventas(year_id, month_id);
CREATE INDEX IF NOT EXISTS idx_ventas_producto  ON fact_ventas(producto_id);
CREATE INDEX IF NOT EXISTS idx_ventas_cliente   ON fact_ventas(cliente_id);
CREATE INDEX IF NOT EXISTS idx_ventas_pais      ON fact_ventas(country);
