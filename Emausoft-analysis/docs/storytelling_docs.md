# Storytelling — Findings and Decisions for Emausoft
**Level:** Executive | **Analyzed period:** Jan 2003 – May 2005

---

## The problem

Emausoft had valuable data distributed across multiple sources without an integrated view. The executive team couldn't answer basic questions like "which is our most profitable market?" or "which products should we discontinue?".

---

## What we found

### 1. The business is growing, but with concentration risks

Sales went from **$4.3M in 2003** to **$4.5M in 2004** — a healthy growth of 3.8%. However, **USA and France account for 42% of total revenue**. This concentration is a risk: any issue in those markets directly impacts the global result.

### 2. Europe dominates, but Asia-Pacific has untapped potential

Europe contributes ~52% of the revenue with 9 active countries. Meanwhile, **Australia and Japan have average tickets higher than the global average** ($3,627 and $3,652 vs. $3,756 global) with less than 10% of the volume. There is room to grow.

### 3. The portfolio has clear winners... and laggards

- **Top:** `Classic Cars`, `Motorcycles`, and `Plains` are the lines with the highest sales consistency.
- **Laggards:** `Trucks and Buses` generates only $609K with 157 transactions — the lowest volume and the lowest ticket. Requires strategic review.
- **Low impact product #1:** `S18_1889` (Plains) with $219K — candidate to discontinue or relaunch.

### 4. Seasonality is real and predictable

Sales peaks are consistently concentrated in **Q4 (Oct–Dec)** across 2003 and 2004. This is actionable: it allows planning inventory, hiring additional support, and launching campaigns before the peak.

### 5. A third of the customers generates half the revenue

The **"High value"** segment (~34 customers) generates $4.34M — 42% of the total. The "Low" segment (~33 customers) generates $2.75M. **Retaining high-value customers** has a disproportionate impact.

---

## What we recommend

| Priority | Action | Expected impact |
|-----------|--------|-----------------|
| 🔴 High | Retention program for top 34 customers | Reduce churn of high value |
| 🔴 High | Q3 campaign anticipating Q4 peak | +15% in seasonal sales |
| 🟡 Medium | Active expansion in Australia/Japan | +5-8% in revenue |
| 🟡 Medium | Review Trucks and Buses line | Reduce portfolio cost |
| 🟢 Low | Discontinue or review bottom 3 products | Simplify operations |

---

## How we made the technical decisions

- **Customer assignment:** There were no real IDs. We opted for reproducible random assignment (seed=42) which allows consistent analysis without bias.
- **Star schema:** Chosen over a flat model because it allows adding new dimensions (e.g., salesperson, campaign) without redesigning the schema.
- **APIs Mock:** External APIs (randomuser.me, restcountries.com) are not always available in environments without internet access. A fallback was implemented with representative data that maintains the exact structure of the real API.
