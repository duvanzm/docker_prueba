# Emausoft Analytics — End-to-End Solution

---

## Description

Emausoft is a technology company that develops SaaS solutions aimed at the
commercial management of small and medium enterprises in Latin America. Its platform
allows managing information related to sales, products, and customers.

---

## Project Structure

```
Emausoft-analysis/
├── schema.sql              → Star model definition (DDL)
├── queries.sql             → SQL queries for the 8 business questions
├── pipeline.py             → Main orchestrator (executes the 4 modules)
├── pyproject.toml          → Project dependencies
├── .env.example            → Reference environment variables
├── .gitignore
│
├── data/
│   ├── generate_mock_data.py       → Generates simulated data for development
│   ├── sales_data_sample.csv       → Main dataset (Kaggle) ← ADD
│   ├── randomuser_response.json    → randomuser.me API Mock
│   └── restcountries_response.json → restcountries.com API Mock
│
├── scripts/
│   ├── 01_eda.py           → Exploration and quality analysis
│   ├── 02_limpieza_carga.py → ETL: cleaning + API consumption + integration
│   ├── 03_analisis.py      → Metrics for the 8 business questions
│   └── 04_sql_pandas.py    → Load to PostgreSQL and relational queries
│
├── docs/
│   ├── eda_reporte.md      → Exploratory analysis findings
│   ├── modelado_docs.md    → Model architecture decisions
│   ├── pipeline_docs.md    → Pipeline technical documentation
│   ├── graficos_docs.md    → Visualizations criteria and description
│   ├── dashboard_docs.md   → Dashboard guide
│   └── storytelling_docs.md → Findings narrative for decision makers
│
└── outputs/
    ├── dashboard.html              → Interactive dashboard ← OPEN HERE
    ├── ventas_integradas.csv       → Integrated main dataset
    ├── df_clientes_limpios.csv     → Cleaned customers
    ├── df_regiones_limpios.csv     → Cleaned regions
    ├── df_productos_limpios.csv    → Catalog built from sales
    ├── *.csv                       → Business questions results
    ├── (PostgreSQL tables)         → Star model loaded in your database
```

---

## Quick Start

### 1. Install dependencies

```bash
pip install pandas requests sqlalchemy psycopg2-binary python-dotenv
```

### 2. Add the sales dataset

Download `sales_data_sample.csv` from:
https://www.kaggle.com/datasets/kyanyoga/sample-sales-data

Place it in `data/sales_data_sample.csv`.

> **No dataset:** The project includes a simulated data generator with the same structure. Run `python data/generate_mock_data.py` and the pipeline will work just the same.

### 3. Execute the complete pipeline

```bash
python pipeline.py
```

Or step by step:

```bash
python pipeline.py --step 1   # EDA
python pipeline.py --step 2   # Cleaning and integration
python pipeline.py --step 3   # Business analysis
python pipeline.py --step 4   # SQL / PostgreSQL
```

### 4. View the dashboard

Open `Dashboard_Emausoft.pbix` in Power BI Desktop.

---

## Data Sources

| Source | Method | Fallback |
|--------|--------|---------|
| `sales_data_sample.csv` | Kaggle (manual download) | Generated mock |
| `randomuser.me/api/?results=100` | URL read from `.env` and consumed with `requests.get()` | `randomuser_response.json` |
| `restcountries.com/v3.1/all` | URL read from `.env` and consumed with `requests.get()` | `restcountries_response.json` |
| Products dataset | Built from sales | — |

---

## Data Model

**Star Schema** architecture:

![Start model](/schema.png)

- `fact_ventas`: main table with metrics (sales, revenue, quantity)
- `dim_productos`: catalog built from `productcode` + `productline`
- `dim_clientes`: 100 customers from the randomuser.me API
- `dim_geografia`: continent/region/subregion from restcountries.com

---

## Answered Questions

#### 1. How have sales evolved over time?:

#### 2. Which countries or regions generate the most revenue?:
USA and Europe account for >80% of sales. Strengthen presence with programs and focus on those markets.

#### 3. Which products have the best performance?:
Classic Cars and Vintage Cars are the top lines. Expand catalog in those categories and review if Ships/Trains justify investment.

#### 4. Which regions show poor performance?:
Countries like Singapore, Switzerland, Belgium, and Denmark have the worst results;

#### 5. Which products have the least impact?:
The entire Trucks and Buses category, along with some specific models of planes and motorcycles.

#### 6. What type of customers generate the most value?:
VIP customers generate the most value; there are only 34 of them.

#### 7. Is there a relationship between location and purchasing behavior?:
Yes. While in the USA they buy in huge quantities, in smaller locations like Japan, Australia, and Finland they buy fewer times but pay much more money per order.

#### 8. What actions would you recommend to the business?:
- Take care of "VIPs": Give exclusive treatment to those 34 best customers so they never leave for the competition.

- Prepare for the end of the year: Since almost everything is sold in the "high season" at the end of the year (last quarter), plan advertising campaigns starting in September.

- Seek high-paying customers: Advertise in Japan and Australia to get more customers there, because we know they easily pay very high invoices.

- Eliminate dead weight: Stop investing in trucks and planes that hardly sell, keep only what brings in money (like Classic Cars).

---
