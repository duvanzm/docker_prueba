# Data Modeling — Emausoft
**Module:** 5 | **Structure:** Star Schema

---

## 1. Architectural decision

We opted for a **star schema** because:

- It facilitates direct analytical queries without complex joins.
- It is the standard in data warehousing for dashboards.
- It allows scaling to BI tools (Power BI, Tableau, Metabase) without changes.

---

## 2. Model structure

```
         dim_productos
         (producto_id)
               │
dim_clientes ──┼── fact_ventas ── dim_geografia
(cliente_id)   │                  (pais_nombre)
               │
         [sales metrics]
```

---

## 3. Tables

### fact_ventas (central table)

| Column | Type | Description |
|---------|------|-------------|
| ordernumber | INT | Order number |
| orderdate | DATE | Transaction date |
| year_id / month_id / qtr_id | INT | Temporal granularity |
| producto_id | INT FK | → dim_productos |
| cliente_id | INT FK | → dim_clientes |
| country | TEXT FK | → dim_geografia |
| quantityordered | INT | Units purchased |
| priceeach | FLOAT | Unit price |
| sales | FLOAT | Total revenue (main metric) |
| revenue | FLOAT | qty × price (derived metric) |
| status | TEXT | Order status |
| dealsize | TEXT | Small / Medium / Large |

### dim_productos

| Column | Type | Description |
|---------|------|-------------|
| producto_id | INT PK | Numeric identifier (generated) |
| producto_nombre | TEXT | Original productCode |
| categoria | TEXT | productLine from the dataset |

### dim_clientes

| Column | Type | Description |
|---------|------|-------------|
| cliente_id | INT PK | 1–100 |
| nombre | TEXT | first + last name (API) |
| ciudad | TEXT | Customer city |
| pais | TEXT | ISO-2 Code |

### dim_geografia

| Column | Type | Description |
|---------|------|-------------|
| pais_nombre | TEXT PK | Full country name |
| region | TEXT | Region (restcountries) |
| subregion | TEXT | Subregion |
| continente | TEXT | Continent |

---

## 4. Relationships and integration decisions

### 4.1 producto_id
`PRODUCTCODE` (text like `S10_1678`) was transformed into an alphabetically ordered sequential integer. The mapping table allows returning to the original code. **Justification:** relational databases require numeric keys for performance and integrity.

### 4.2 cliente_id — assignment logic
The sales dataset does not contain explicit customers. We opted for **random assignment with fixed seed (42)**, which guarantees reproducibility.

Evaluated alternatives:

| Alternative | Pro | Con |
|-------------|-----|--------|
| Random (chosen) | Simple, reproducible | Does not reflect real relationship |
| By customer's country | More realistic | API customers have ISO-2, sales have full country |
| By CUSTOMERNAME | Would use existing data | The field is not a real ID |

### 4.3 Geographic enrichment
`ventas.country` (normalized text) joins with `dim_geografia.pais_nombre`. The ~5% of rows without a match receive `NULL` in region/continent and are preserved so as not to lose sales data.

---

## 5. Data Flow

```
sales_data_sample.csv
       │
       ├─► limpiar_ventas()       → df_ventas (normalized + producto_id)
       └─► construir_productos()  → dim_productos

randomuser.me API (or mock)
       └─► consumir_clientes()    → dim_clientes

restcountries.com API (or mock)
       └─► consumir_regiones()    → dim_geografia

       integrar()
       ├── df_ventas + cliente_id (random assignment)
       └── df_ventas + dim_geografia (LEFT JOIN by country)
               │
               └─► ventas_integradas.csv → fact_ventas (PostgreSQL)
```
