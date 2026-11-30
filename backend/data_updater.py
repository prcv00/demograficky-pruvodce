"""
Data pipeline: stáhne otevřená data ČSÚ, vyčistí je a uloží do SQLite.

Zdroje (všechny za obce, aktuální číselník obcí):
  - Databáze MOS – otevřená data: roční stav a pohyb obyvatel, věk 0–14 / 65+, dokončené byty, mateřské školy
  - Sčítání 2021 – otevřená data: obyvatelé podle 5letých skupin a pohlaví (pyramida, 80+) a podle
    jednotek věku (děti 3–5 a 6–14; ČSÚ je zveřejňuje jen za obce s 1 000 a více obyvateli)
  - DataStat RSO05: příslušnost obcí do krajů

Hodnoty za kraje a ČR se počítají součtem obcí ze stejných dat a stejného roku (kvůli srovnatelnosti),
u Sčítání se berou přímo řádky za kraje a ČR. Dál se s nimi pracuje stejně jako s obcí.
Údaje ze Sčítání se ukládají do `yearly_stat` s rokem 2021 (ukazatele census_*).

Spuštění: python data_updater.py   (stažená data se ukládají do data/raw, napodruhé se nestahují znovu)
"""
import sqlite3
import urllib.request
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).parent / "data"
RAW_DIR = DATA_DIR / "raw"
DB_PATH = DATA_DIR / "demography.db"

MOS_URL = "https://opendata.csu.gov.cz/soubory/od/od_mos01/"
MOS_YEARS = range(2015, 2026)
CENSUS_URL = "https://csu.gov.cz/docs/107508/"
CENSUS_AGE1 = "2a435746-ada6-36ff-88ab-0773089ddd27/sldb2021_vek1_pohlavi.csv"  # jednotky věku
CENSUS_AGE5 = "669330fa-7201-a927-a7c8-16e45db63de0/sldb2021_vek5_pohlavi.csv"  # 5leté skupiny
PYRAMID_TOP_AGE = 85  # nejvyšší skupina pyramidy = 85+
REGIONS_URL = "https://data.csu.gov.cz/opendata/sady/RSO05/distribuce/csv"

# kód ukazatele MOS -> název v databázi
MOS_INDICATORS = {
    "110900": "population",           # počet obyvatel k 31. 12.
    "110200": "births",               # živě narození
    "110400": "immigrants",           # přistěhovalí
    "110500": "emigrants",            # vystěhovalí
    "110930": "age_0_14",             # obyvatelé ve věku 0–14 k 31. 12.
    "110990": "age_65_plus",          # obyvatelé ve věku 65+ k 31. 12.
    "121800": "dwellings_completed",  # dokončené byty
    "040300": "kindergartens",        # mateřské školy v obci
    "040310": "kindergarten_children",  # děti v mateřských školách v obci
}
COUNTRY = ("CZ", "Česko")


def download(url: str, fileName: str) -> Path:
    path = RAW_DIR / fileName
    if not path.exists():
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        print(f"Stahuji {url}")
        urllib.request.urlretrieve(url, path)
    return path


def readCsv(path: Path, **kwargs) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str, **kwargs)
    df.columns = df.columns.str.strip()
    return df


def loadMunicipalities() -> pd.DataFrame:
    """Aktuální číselník obcí s okresem a krajem."""
    uzemi = readCsv(download(MOS_URL + "mos_uzemi.csv", "mos_uzemi.csv")).query("platido == '9999'")
    regions = readCsv(download(REGIONS_URL, "RSO05.csv"))
    regions = regions[(regions.TYPPROSJED3 == "301") & (regions.CasR == regions.CasR.max())]
    regions = regions.rename(columns={"UZ25.OBEC": "code", "UZ25.KRAJ": "region_code", "Kraje a obce-Kraj": "region_name"})
    return (
        uzemi.rename(columns={"koduzemi": "code", "obec": "name", "okres": "district"})
        .merge(regions[["code", "region_code", "region_name"]], on="code")
        [["code", "name", "district", "region_code", "region_name"]]
    )


def loadMos(codes: set) -> pd.DataFrame:
    frames = []
    for year in MOS_YEARS:
        df = readCsv(download(f"{MOS_URL}mos_data_{year}.csv", f"mos_data_{year}.csv"))
        frames.append(df[df.kodukaz.isin(MOS_INDICATORS) & df.koduzemi.isin(codes)])
    df = pd.concat(frames)
    return pd.DataFrame({
        "territory_code": df.koduzemi,
        "year": df.rok.astype(int),
        "indicator": df.kodukaz.map(MOS_INDICATORS),
        "value": pd.to_numeric(df.hodnota, errors="coerce"),
    }).dropna()


def loadCensus(file: str, territories: pd.DataFrame) -> pd.DataFrame:
    """Sčítání 2021: territory_code, age_from, sex (None = celkem), count – za obce, kraje a ČR."""
    df = readCsv(download(CENSUS_URL + file, file.split("/")[1])).dropna(subset=["vek_kod"])
    codeByName = territories[territories.level == "kraj"].set_index("name").code
    df["territory_code"] = df.uzemi_kod.where(df.uzemi_cis == "43")
    df.loc[df.uzemi_cis == "100", "territory_code"] = df.uzemi_txt.map(codeByName)
    df.loc[df.uzemi_cis == "97", "territory_code"] = COUNTRY[0]
    df = df[df.territory_code.isin(territories.code)]
    return pd.DataFrame({
        "territory_code": df.territory_code,
        "age_from": df.vek_kod.str[3:6].astype(int),  # 1300050009 -> 5, 1000030003 -> 3, 100+ -> 100
        "sex": df.pohlavi_kod.map({"1": "M", "2": "F"}),
        "count": df.hodnota.astype(int),
    })


def censusStats(age1: pd.DataFrame, age5: pd.DataFrame) -> pd.DataFrame:
    """Souhrnné údaje ze Sčítání ve formátu yearly_stat."""
    def total(df, name, ageFrom, ageTo=200):
        rows = df[df.sex.isna() & df.age_from.between(ageFrom, ageTo - 1)]
        return rows.groupby("territory_code", as_index=False)["count"].sum().assign(indicator=name)

    stats = pd.concat([
        total(age5, "census_population", 0),
        total(age5, "census_age_80_plus", 80),
        total(age1, "census_age_3_5", 3, 6),
        total(age1, "census_age_6_14", 6, 15),
    ])
    return stats.rename(columns={"count": "value"}).assign(year=2021)


def pyramidData(age5: pd.DataFrame) -> pd.DataFrame:
    df = age5.dropna(subset=["sex"]).assign(age_from=lambda d: d.age_from.clip(upper=PYRAMID_TOP_AGE))
    return df.groupby(["territory_code", "age_from", "sex"], as_index=False)["count"].sum()


def addAggregates(df: pd.DataFrame, municipalities: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Přidá řádky za kraje a ČR jako součet obcí."""
    regionOf = municipalities.set_index("code").region_code
    regions = df.assign(territory_code=df.territory_code.map(regionOf))
    country = df.assign(territory_code=COUNTRY[0])
    sums = [x.groupby(["territory_code", *keys], as_index=False).sum(numeric_only=True) for x in (regions, country)]
    return pd.concat([df, *sums], ignore_index=True)


def buildTerritories(municipalities: pd.DataFrame) -> pd.DataFrame:
    regions = municipalities[["region_code", "region_name"]].drop_duplicates()
    return pd.concat([
        municipalities.assign(level="obec"),
        pd.DataFrame({"code": regions.region_code, "name": regions.region_name, "level": "kraj"}),
        pd.DataFrame({"code": [COUNTRY[0]], "name": [COUNTRY[1]], "level": "stat"}),
    ], ignore_index=True)


def saveToDb(tables: dict[str, pd.DataFrame], dbPath: Path = DB_PATH) -> None:
    dbPath.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(dbPath) as conn:
        for name, df in tables.items():
            df.to_sql(name, conn, if_exists="replace", index=False)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_yearly ON yearly_stat (territory_code)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_census ON census_age (territory_code)")


def main() -> None:
    municipalities = loadMunicipalities()
    territories = buildTerritories(municipalities)
    age1, age5 = loadCensus(CENSUS_AGE1, territories), loadCensus(CENSUS_AGE5, territories)
    mos = addAggregates(loadMos(set(municipalities.code)), municipalities, ["year", "indicator"])
    saveToDb({
        "territory": territories,
        "yearly_stat": pd.concat([mos, censusStats(age1, age5)], ignore_index=True),
        "census_age": pyramidData(age5),
    })
    print(f"Uloženo {len(municipalities)} obcí do {DB_PATH}")


if __name__ == "__main__":
    main()
