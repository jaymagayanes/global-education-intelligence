# Global Education Intelligence Platform

A full-stack data analytics project built with Python and R Shiny, analyzing 
World Bank education data across 261 countries from 2000 to 2023.

🔗 **Live Dashboard:** https://jaymagayanes.shinyapps.io/data_analyst

---

## What it does

This project answers three questions about global education:

**Past — What happened?**
Explores historical trends in literacy, enrollment, internet access, and GDP. 
Documents data quality issues (72% missing literacy data) and applies 
statistically justified handling rather than silent dropping.

**Present — What's happening now?**
Introduces the Education Opportunity Index (EOI), a composite score I designed 
to measure how ready a country's population is to engage with English-language 
education products. Weighted across four indicators:
- Literacy rate (35%)
- Primary enrollment (25%)
- Internet access (25%)
- GDP per capita (15%)

**Future — What happens next?**
Uses linear regression on EOI trends from 2010–2023 to estimate each country's 
annual improvement rate. An opportunity matrix plots current score vs growth 
rate to identify frontier markets.

---

## Tech stack

| Layer | Tool |
|---|---|
| Data source | World Bank API |
| ETL pipeline | Python (requests, pandas, sqlalchemy) |
| Database | PostgreSQL via Supabase |
| Dashboard | R Shiny + ggplot2 + plotly |
| Deployment | shinyapps.io |

---

## Files

- `etl.py` — Python script that fetches World Bank data and loads it into Supabase
- `app.R` — R Shiny dashboard with three analytical
