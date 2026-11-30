"""
Data pipeline: připraví demografická data obcí a uloží je do SQLite.

Výstupní tabulka `population` je v "dlouhém" formátu stejně jako otevřená data ČSÚ
(sada "Věkové složení obyvatel"): jeden řádek = obec × rok × věková skupina × pohlaví.

Pro napojení na skutečná data stačí napsat funkci `loadCsuData()`, která vrátí
DataFrame se stejnými sloupci jako `createMockData()`, a zavolat ji v `main()`.
"""
import random
import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).parent / "data" / "demography.db"
YEARS = (2019, 2024)
AGE_GROUPS = list(range(0, 90, 5))  # dolní hranice 5letých skupin, 85 = 85+

# Přibližné věkové složení ČR (relativní váhy pro skupiny 0–4 … 85+)
BASE_WEIGHTS = [5.2, 5.4, 5.3, 4.6, 4.8, 6.0, 6.6, 7.6, 8.4, 7.4,
                6.4, 6.3, 6.4, 6.5, 5.6, 4.0, 2.4, 1.6]

# Ukázkové obce: (kód obce, název, počet obyvatel, koef. mladých, koef. seniorů, trend dětí 2019→2024)
MOCK_MUNICIPALITIES = [
    (554782, "Praha", 1_350_000, 1.0, 0.95, 1.00),
    (582786, "Brno", 400_000, 1.0, 1.00, 1.02),
    (554821, "Ostrava", 280_000, 0.9, 1.20, 0.92),
    (539384, "Jesenice", 11_000, 1.6, 0.60, 1.25),       # rostoucí suburbium
    (500011, "Horní Stará Ves", 350, 0.6, 1.70, 0.85),   # fiktivní stárnoucí vesnice
]


def createMockData(seed: int = 42) -> pd.DataFrame:
    rng = random.Random(seed)
    rows = []
    for code, name, population, youthFactor, seniorFactor, childTrend in MOCK_MUNICIPALITIES:
        weights = [
            w * (youthFactor if age < 15 or 30 <= age < 45 else 1) * (seniorFactor if age >= 65 else 1)
            for age, w in zip(AGE_GROUPS, BASE_WEIGHTS)
        ]
        for year in YEARS:
            for age, w in zip(AGE_GROUPS, weights):
                # starší rok: dětí bylo méně/více podle trendu
                yearFactor = 1 / childTrend if year == YEARS[0] and age < 15 else 1
                count = population * w / sum(weights) * yearFactor * rng.uniform(0.97, 1.03)
                femaleShare = 0.49 + max(0, age - 50) * 0.005  # ženy se dožívají vyššího věku
                for sex, share in (("M", 1 - femaleShare), ("F", femaleShare)):
                    rows.append((code, name, year, age, sex, round(count * share)))

    return pd.DataFrame(rows, columns=["municipality_code", "municipality_name", "year", "age_from", "sex", "count"])


def cleanData(df: pd.DataFrame) -> pd.DataFrame:
    """Společné čištění pro mock i reálná data."""
    return (
        df.dropna()
        .astype({"municipality_code": int, "year": int, "age_from": int, "count": int})
        .query("count >= 0")
        .groupby(["municipality_code", "municipality_name", "year", "age_from", "sex"], as_index=False)["count"].sum()
    )


def saveToDb(df: pd.DataFrame, dbPath: Path = DB_PATH) -> None:
    dbPath.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(dbPath) as conn:
        df.to_sql("population", conn, if_exists="replace", index=False)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_population_code ON population (municipality_code)")


def main() -> None:
    df = cleanData(createMockData())
    saveToDb(df)
    print(f"Uloženo {len(df)} řádků ({df.municipality_code.nunique()} obcí) do {DB_PATH}")


if __name__ == "__main__":
    main()
