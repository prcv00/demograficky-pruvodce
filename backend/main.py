import sqlite3

import pandas as pd
from fastapi import FastAPI, HTTPException

from data_updater import DB_PATH
from expertRules import evaluateRules
from indicators import buildPyramid, computeIndicators

app = FastAPI(title="Demografický průvodce starosty")


def query(sql: str, params: tuple = ()) -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(sql, conn, params=params)


@app.get("/api/municipalities")
def searchMunicipalities(q: str = ""):
    df = query(
        "SELECT DISTINCT municipality_code AS code, municipality_name AS name FROM population "
        "WHERE municipality_name LIKE ? ORDER BY municipality_name LIMIT 20",
        (f"%{q}%",),
    )
    return df.to_dict("records")


@app.get("/api/municipality/{code}")
def getMunicipality(code: int):
    df = query("SELECT * FROM population WHERE municipality_code = ?", (code,))
    if df.empty:
        raise HTTPException(404, "Obec nenalezena")

    indicators = computeIndicators(df)
    return {
        "code": code,
        "name": df.municipality_name.iloc[0],
        "indicators": indicators,
        "pyramid": buildPyramid(df),
        "advice": evaluateRules(indicators),
    }
