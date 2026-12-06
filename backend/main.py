import sqlite3
import unicodedata
from functools import cache

import pandas as pd
from fastapi import FastAPI, HTTPException

from data_updater import COUNTRY, DB_PATH
from expertRules import evaluateRules
from indicators import buildCards, buildGlance, buildPyramid, buildTrend, computeIndicators

app = FastAPI(title="Demografický průvodce starosty")


def query(sql: str, params: tuple = ()) -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(sql, conn, params=params)


def searchKey(text: str) -> str:
    """Bez diakritiky a velikosti písmen: 'Jáchymov' -> 'jachymov'."""
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().casefold()


@cache
def municipalities() -> pd.DataFrame:
    df = query("SELECT code, name, district FROM territory WHERE level = 'obec' ORDER BY name")
    return df.assign(key=df.name.map(searchKey))


def indicatorsFor(code: str) -> tuple[dict, pd.DataFrame]:
    yearly = query("SELECT year, indicator, value FROM yearly_stat WHERE territory_code = ?", (code,))
    return computeIndicators(yearly), yearly


@app.get("/api/municipalities")
def searchMunicipalities(q: str = ""):
    df = municipalities()
    return df[df.key.str.contains(searchKey(q), regex=False)].head(20)[["code", "name", "district"]].to_dict("records")


@app.get("/api/municipality/{code}")
def getMunicipality(code: str):
    territory = query("SELECT * FROM territory WHERE code = ? AND level = 'obec'", (code,))
    if territory.empty:
        raise HTTPException(404, "Obec nenalezena")
    info = territory.iloc[0]

    obec, yearly = indicatorsFor(code)
    kraj, _ = indicatorsFor(info.region_code)
    cr, _ = indicatorsFor(COUNTRY[0])
    return {
        "code": code,
        "name": info["name"],
        "district": info.district,
        "regionName": info.region_name,
        "year": obec["year"],
        "glance": buildGlance(obec, kraj, cr),
        "cards": buildCards(obec, kraj, cr),
        "trend": buildTrend(yearly),
        "pyramid": buildPyramid(query("SELECT * FROM census_age WHERE territory_code = ?", (code,))),
        "advice": evaluateRules(obec, kraj, cr),
    }
