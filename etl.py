import requests
import pandas as pd
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
from sqlalchemy import create_engine, text

# ── CONFIG ──────────────────────────────────────────────────────────────────
# Paste your Supabase connection string here
DB_URL = "postgresql://postgres:32%40Mistergwapo@db.xowrwrhqomraougstwnn.supabase.co:5432/postgres?sslmode=require"

# World Bank indicators we want
# Each one has a code and a friendly name
INDICATORS = {
    "SE.ADT.LITR.ZS":   "literacy_rate",
    "SE.PRM.ENRR":      "primary_enrollment",
    "SE.SEC.ENRR":      "secondary_enrollment",
    "NY.GDP.PCAP.CD":   "gdp_per_capita",
    "IT.NET.USER.ZS":   "internet_access",
    "SP.POP.1564.TO.ZS":"youth_population_pct",
    "SP.POP.TOTL":      "total_population",
}

YEARS = list(range(2000, 2024))

# ── FETCH FROM WORLD BANK ────────────────────────────────────────────────────
def fetch_indicator(indicator_code, friendly_name):
    print(f"Fetching {friendly_name}...")
    records = []
    page = 1

    while True:
        url = (
            f"https://api.worldbank.org/v2/country/all/indicator/{indicator_code}"
            f"?format=json&per_page=1000&page={page}"
            f"&date={YEARS[0]}:{YEARS[-1]}"
        )
        response = requests.get(url, verify=False)
        data = response.json()

        # World Bank returns [metadata, data]
        if len(data) < 2 or not data[1]:
            break

        for entry in data[1]:
            if entry["value"] is not None and entry["countryiso3code"]:
                records.append({
                    "country_code": entry["countryiso3code"],
                    "country_name": entry["country"]["value"],
                    "year":         int(entry["date"]),
                    friendly_name:  float(entry["value"]),
                })

        # Check if there are more pages
        total_pages = data[0]["pages"]
        if page >= total_pages:
            break
        page += 1

    return pd.DataFrame(records)

# ── MAIN ─────────────────────────────────────────────────────────────────────
def main():
    # Fetch all indicators and merge them into one wide table
    combined = None

    for code, name in INDICATORS.items():
        df = fetch_indicator(code, name)
        if df.empty:
            print(f"  Warning: no data for {name}, skipping.")
            continue

        if combined is None:
            combined = df
        else:
            combined = pd.merge(
                combined, df,
                on=["country_code", "country_name", "year"],
                how="outer"
            )

    # Basic cleaning
    combined = combined.dropna(subset=["country_code", "year"])
    combined = combined[combined["country_code"].str.len() == 3]  # remove non-country aggregates
    combined = combined.sort_values(["country_code", "year"])
    combined = combined.reset_index(drop=True)

    print(f"\nTotal rows fetched: {len(combined)}")
    print(combined.head())

    # ── LOAD INTO SUPABASE ───────────────────────────────────────────────────
    print("\nConnecting to Supabase...")
    engine = create_engine(DB_URL)

    with engine.connect() as conn:
        # Create table if it doesn't exist
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS world_education (
                id               SERIAL PRIMARY KEY,
                country_code     VARCHAR(3),
                country_name     VARCHAR(100),
                year             INTEGER,
                literacy_rate          FLOAT,
                primary_enrollment     FLOAT,
                secondary_enrollment   FLOAT,
                gdp_per_capita         FLOAT,
                internet_access        FLOAT,
                youth_population_pct   FLOAT,
                total_population       FLOAT
            )
        """))
        conn.execute(text("DELETE FROM world_education"))  # clear old data on re-run
        conn.commit()

    # Write data
    combined.to_sql("world_education", engine, if_exists="append", index=False)
    print("Done! Data loaded into Supabase.")

if __name__ == "__main__":
    main()