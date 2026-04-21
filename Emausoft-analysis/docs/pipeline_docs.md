# Pipeline — Technical Documentation
**Case:** Emausoft | **Module:** 5

---

## General Architecture

```
[Sources]          [Processing]           [Outputs]
─────────          ──────────────         ─────────
Kaggle CSV    ──►  01_eda.py         ──►  (console)
randomuser    ──►  02_limpieza_carga ──►  outputs/ventas_integradas.csv
restcountries ──►                    ──►  outputs/df_clientes_limpios.csv
(or mocks)                           ──►  outputs/df_regiones_limpios.csv
                                     ──►  outputs/df_productos_limpios.csv
                   03_analisis.py    ──►  outputs/*.csv
                   04_sql_pandas.py  ──►  PostgreSQL (fact_ventas tables, dim_*)
                                     ──►  outputs/sql_*.csv
```

---

## Execution

```bash
# Complete pipeline (recommended)
python pipeline.py

# Step by step
python pipeline.py --step 1   # EDA
python pipeline.py --step 2   # Cleaning and integration
python pipeline.py --step 3   # Analysis
python pipeline.py --step 4   # SQL
```

---

## Modules

### 01_eda.py
Loads the raw CSV and executes exploratory analysis: structure, data quality (nulls, duplicates, formats), statistical distribution, and early aggregations by key dimensions.

**Does not modify data.** Only inspects and reports.

### 02_limpieza_carga.py
Main ETL process:

1. **Sales:** column selection, date and country normalization, duplicate removal, numeric `producto_id` creation.
2. **Customers:** consumes the URL defined in `API_URL_CLIENTES` inside `.env`. If the API is unavailable, uses the mock `data/randomuser_response.json`.
3. **Regions:** consumes the URL defined in `API_URL_REGIONES` inside `.env`. Fallback to `data/restcountries_response.json`.
4. **Products:** built from `df_ventas` using `productcode` + `productline` and exposing `producto_id`, `producto_nombre`, `descripcion`, and `categoria`.
5. **Integration:** `cliente_id` assignment prioritizing lookup by country and, if no match exists, reproducible random fallback; then geographic enrichment by LEFT JOIN.

### 03_analisis.py
Generates analytical metrics for the 8 business questions. Reads from `/outputs/`. Exports one CSV per analysis.

### 04_sql_pandas.py
Loads the 4 datasets into PostgreSQL as a star schema and executes SQL queries equivalent to the pandas analyses. The connection is established from `DATABASE_URL` or from `DB_HOST`/`DB_PORT`/`DB_USER`/`DB_PASSWORD`/`DB_NAME`.

---

## Dependencies

```toml
[tool.poetry.dependencies]
python         = "^3.10"
pandas         = "^2.0"
requests       = "^2.31"
sqlalchemy     = "^2.0"
psycopg2-binary = "^2.9"
python-dotenv  = "^1.0"
```

No visualization libraries are required on the backend (the dashboard is independent).

---

## Outputs Structure

| File | Description |
|---------|-------------|
| `ventas_integradas.csv` | Main dataset with all dimensions |
| `df_clientes_limpios.csv` | 100 cleaned customers from the API |
| `df_regiones_limpios.csv` | Geographic information of countries |
| `df_productos_limpios.csv` | Cleaned products catalog |
| `ventas_evolucion_temporal.csv` | Q1 result: temporal sales evolution |
| `ingresos_por_pais.csv` | Q2 result: countries/regions with highest revenue |
| `ingresos_por_region.csv` | Q2 result: revenue by continent |
| `productos_mejor_desempeno.csv` | Q3 result: best performing products |
| `ventas_por_linea_producto.csv` | Q3 result: sales by product line |
| `regiones_bajo_rendimiento.csv` | Q4 result: poor performing regions |
| `productos_menor_impacto.csv` | Q5 result: least impactful products |
| `clientes_mayor_valor.csv` | Q6 result: highest value customers |
| `segmentacion_clientes_valor.csv` | Q6 result: customer segmentation |
| `ubicacion_y_comportamiento_compra.csv` | Q7 result: location vs buying behavior |
| `PostgreSQL` | Relational database with the star schema |
