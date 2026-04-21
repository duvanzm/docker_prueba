# EDA — Exploratory Data Analysis Report
**Case:** Emausoft | **Module:** 5

---

## 1. Analyzed Source

`sales_data_sample.csv` — 2,823 sales transactions between January 2003 and May 2005.

---

## 2. Structure

| Dimension | Value |
|-----------|-------|
| Rows | 2,823 |
| Columns | 22 |
| Period | January 2003 – May 2005 |
| Unique products | 34 |
| Countries | 15 |

**Selected columns for analysis** (out of 22 available):

`ORDERNUMBER`, `ORDERDATE`, `PRODUCTCODE`, `PRODUCTLINE`, `QUANTITYORDERED`, `PRICEEACH`, `SALES`, `COUNTRY`, `CITY`, `STATUS`, `DEALSIZE`, `YEAR_ID`, `MONTH_ID`, `QTR_ID`

**Decision:** Contact columns (`PHONE`, `CONTACTLASTNAME`, etc.) were excluded as they provide no analytical value and for privacy reasons.

---

## 3. Data Quality

| Issue | Finding | Action |
|----------|----------|--------|
| Null values | None in key columns | — |
| Exact duplicates | 0 | — |
| Date format | `MM/DD/YYYY HH:MM` as string | Parsed to `datetime` |
| Country "USA" vs "United States" | Name inconsistency | Normalized to "United States" |
| Country "UK" vs "United Kingdom" | Name inconsistency | Normalized to "United Kingdom" |

---

## 4. Distribution of numerical variables

| Metric | QUANTITYORDERED | PRICEEACH | SALES |
|---------|----------------|-----------|-------|
| Mean | 58.9 | $63.80 | $3,755 |
| Median | 59 | $64.14 | $3,412 |
| Min | 20 | $26.92 | $527 |
| Max | 97 | $100.00 | $10,357 |

> **Observation:** The `SALES` distribution is moderately right-skewed — a few large orders raise the average. The median ticket ($3,412) is more representative of the typical business.

---

## 5. Key categorical variables

**STATUS:** The vast majority of orders have a `Shipped` status. About 5% are `Cancelled` or `On Hold`, which may indicate fulfillment issues to investigate.

**PRODUCTLINE:** 7 lines. `Classic Cars` and `Vintage Cars` dominate in sales value.

**DEALSIZE:** ~45% `Medium`, ~40% `Small`, ~15% `Large`. Large deals contribute disproportionately more revenue.

**COUNTRY:** 15 countries. USA accounts for ~29% of transactions.

---

## 6. Preliminary findings

- The year 2005 is incomplete (only until May), artificially reducing its totals.
- There is no directly identifiable customer column in the sales dataset.
- `PRODUCTCODE` is not numeric: requires transformation for model relationships.
- The `SALES` column and `QUANTITYORDERED * PRICEEACH` are not identical (possible applied discounts), making `SALES` the canonical revenue metric.
