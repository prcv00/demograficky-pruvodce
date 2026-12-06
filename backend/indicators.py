"""
Výpočet ukazatelů z tabulky yearly_stat (stejně pro obec, kraj i ČR) a jejich podoba pro frontend.

Web záměrně neukazuje předpovědi pro obec (pro malé územní celky jsou málo spolehlivé – Jirásek, 2025, s. 5),
jen vývoj posledních let.
"""
import pandas as pd

from czech import bornSentence, changeSentence, children, plural

CENSUS_YEAR = 2021
MOS_SOURCE = "ČSÚ, Databáze MOS"
CENSUS_SOURCE = "ČSÚ, Sčítání 2021"
# ČSÚ od roku 2021 počítá počet obyvatel od výsledků Sčítání 2021 a starší roky zpětně nepřepočítává (zlom v řadě).
CENSUS_BREAK_NOTE = "Změna zahrnuje i přepočet počtu obyvatel podle Sčítání 2021 (zlom v řadě v roce 2021)."


def percentChange(old, new):
    return round((new - old) / old * 100, 1) if old and new is not None else None


def ratio(part, whole, base=100, digits=1):
    return round(part / whole * base, digits) if part is not None and whole else None


def minus(a, b):
    return None if a is None or b is None else a - b


def plus(a, b):
    return None if a is None or b is None else a + b


def count(value) -> str:
    return "–" if value is None else f"{value:.0f}"


def computeIndicators(yearly: pd.DataFrame) -> dict:
    """yearly: řádky yearly_stat jednoho území (sloupce year, indicator, value)."""
    table = yearly.pivot_table(index="year", columns="indicator", values="value", aggfunc="sum")

    def get(indicator, year):
        value = table.at[year, indicator] if year in table.index and indicator in table else None
        return None if pd.isna(value) else float(value)

    def total(indicator, fromYear, toYear):
        values = [get(indicator, y) for y in range(fromYear, toYear + 1)]
        return None if None in values else sum(values)

    def lastYear(indicator):
        return int(table[indicator].last_valid_index()) if indicator in table else None

    last = lastYear("population")
    dwellingsYear = lastYear("dwellings_completed")
    kindergartenYear = lastYear("kindergarten_children")
    population = get("population", last)
    migration = minus(total("immigrants", last - 4, last), total("emigrants", last - 4, last))
    birthsLast3, birthsPrevious3 = total("births", last - 2, last), total("births", last - 5, last - 3)

    return {
        "year": last,
        "population": population,
        "populationChange10y": percentChange(get("population", last - 10), population),
        "birthsLast3": birthsLast3,
        "birthsPrevious3": birthsPrevious3,
        "birthsChange": percentChange(birthsPrevious3, birthsLast3),
        "children0to14Change": percentChange(get("age_0_14", 2019), get("age_0_14", last)),
        "children3to5": get("census_age_3_5", CENSUS_YEAR),
        "children6to14": get("census_age_6_14", CENSUS_YEAR),
        "schoolAgeShare": ratio(plus(get("census_age_3_5", CENSUS_YEAR), get("census_age_6_14", CENSUS_YEAR)),
                                get("census_population", CENSUS_YEAR)),
        "seniorsShare": ratio(get("age_65_plus", last), population),
        "seniors80Share": ratio(get("census_age_80_plus", CENSUS_YEAR), get("census_population", CENSUS_YEAR)),
        "agingIndex": ratio(get("age_65_plus", last), get("age_0_14", last), digits=0),
        "netMigration": migration,
        "netMigrationRate": ratio(migration, total("population", last - 4, last), base=1000),  # roční průměr na 1 000 obyv.
        "kindergartenYear": kindergartenYear,
        "kindergartens": get("kindergartens", kindergartenYear),
        "kindergartenChildren": get("kindergarten_children", kindergartenYear),
        "dwellingsYear": dwellingsYear,
        "dwellings5y": total("dwellings_completed", dwellingsYear - 4, dwellingsYear),
        "populationGrowth5y": minus(get("population", dwellingsYear), get("population", dwellingsYear - 5)),
        "dwellingsRate": ratio(total("dwellings_completed", dwellingsYear - 4, dwellingsYear), get("population", dwellingsYear), base=1000),
    }


def kindergartenText(obec: dict) -> str | None:
    if obec["kindergartens"] is None:
        return None
    if not obec["kindergartens"]:
        return f"V obci nebyla v roce {obec['kindergartenYear']} mateřská škola."
    n = obec["kindergartenChildren"]
    return f"V roce {obec['kindergartenYear']} chodil{plural(n, 'o', 'y', 'o')} do mateřské školy v obci {children(n)}."


def buildCards(obec: dict, kraj: dict, cr: dict) -> list[dict]:
    """Karty ukazatelů: hodnota obce, srovnání s krajem a ČR, věta „co to znamená“ a zdroj."""
    y = obec["year"]

    def compare(label, key, unit, signed=False):
        """signed: zobrazit znaménko (změny a salda)"""
        return {"label": label, "unit": unit, "signed": signed, "municipality": obec[key], "region": kraj[key], "country": cr[key]}

    return [
        {
            "id": "population", "title": "Počet obyvatel", "value": obec["population"], "unit": "",
            "comparisons": [compare(f"Změna {y - 10}–{y}", "populationChange10y", "%", True)],
            "meaning": "Ukazuje, jestli obec roste, nebo ubývá – od toho se odvíjí potřeba škol, služeb i bydlení.",
            "note": CENSUS_BREAK_NOTE,
            "source": f"{MOS_SOURCE}, stav k 31. 12. {y}",
        },
        {
            "id": "births", "title": f"Narození {y - 2}–{y}", "value": obec["birthsLast3"], "unit": "",
            "detail": None if obec["birthsPrevious3"] is None else f"V letech {y - 5}–{y - 3} {bornSentence(obec['birthsPrevious3'])}.",
            "comparisons": [compare("Změna proti předchozím 3 letům", "birthsChange", "%", True)],
            "meaning": "Děti narozené v obci za poslední tři roky budou za pár let potřebovat místo ve školce a ve škole.",
            "source": f"{MOS_SOURCE}, {y - 5}–{y}",
        },
        {
            "id": "children", "title": f"Děti ve věku MŠ (3–5) / ZŠ (6–14), {CENSUS_YEAR}",
            "value": None if obec["children3to5"] is None else f"{count(obec['children3to5'])} / {count(obec['children6to14'])}",
            "unit": "",
            "detail": " ".join(filter(None, [
                None if obec["children3to5"] is not None else "ČSÚ tento údaj zveřejňuje jen za obce s 1 000 a více obyvateli.",
                kindergartenText(obec),
            ])),
            "comparisons": [compare("Podíl dětí 3–14 let (2021)", "schoolAgeShare", "%"),
                            compare(f"Změna počtu dětí 0–14 let, 2019–{y}", "children0to14Change", "%", True)],
            "meaning": "Děti ve věku 3–5 let chodí do mateřské školy, děti ve věku 6–14 let do základní školy.",
            "note": f"Změna počtu dětí 2019–{y} zahrnuje i přepočet podle Sčítání 2021 (zlom v řadě v roce 2021).",
            "source": f"{CENSUS_SOURCE} (počty dětí); {MOS_SOURCE} (změna 2019–{y}, mateřské školy {obec['kindergartenYear']})",
        },
        {
            "id": "seniors", "title": "Senioři 65+", "value": obec["seniorsShare"], "unit": "%",
            "comparisons": [compare("Podíl 65+", "seniorsShare", "%"), compare("Podíl 80+ (2021)", "seniors80Share", "%")],
            "meaning": "Podíl seniorů ukazuje, kolik lidí může potřebovat služby blízko domova; nejrychleji přibývá lidí nad 80 let.",
            "source": f"{MOS_SOURCE} {y} (65+); {CENSUS_SOURCE} (80+)",
        },
        {
            "id": "agingIndex", "title": "Index stáří", "value": obec["agingIndex"], "unit": "",
            "comparisons": [compare("Seniorů na 100 dětí", "agingIndex", "")],
            "meaning": "Kolik seniorů (65+) připadá na 100 dětí do 15 let – nad 100 je v obci víc seniorů než dětí.",
            "source": f"{MOS_SOURCE}, stav k 31. 12. {y}",
        },
        {
            "id": "migration", "title": f"Saldo stěhování {y - 4}–{y}", "value": obec["netMigration"],
            "unit": plural(abs(obec["netMigration"] or 0), "osoba", "osoby", "osob"),
            "comparisons": [compare("Ročně na 1 000 obyvatel", "netMigrationRate", "‰", True)],
            "meaning": "Kladné číslo znamená, že se do obce víc lidí přistěhovalo, než se z ní odstěhovalo.",
            "source": f"{MOS_SOURCE}, {y - 4}–{y}",
        },
        {
            "id": "dwellings", "title": f"Dokončené byty {obec['dwellingsYear'] - 4}–{obec['dwellingsYear']}",
            "value": obec["dwellings5y"], "unit": "",
            "detail": None if obec["populationGrowth5y"] is None
            else changeSentence("Počet obyvatel za stejné období", obec["populationGrowth5y"]) + ".",
            "note": "Zahrnuje i byty v nástavbách a přestavbách, nejde přímo o zastavěnou plochu.",
            "comparisons": [compare("Bytů na 1 000 obyvatel", "dwellingsRate", "")],
            "meaning": "Srovnání nové výstavby s růstem obyvatel; podobně cíl udržitelného rozvoje 11.3.1 porovnává růst zastavěné plochy s růstem obyvatel.",
            "source": f"{MOS_SOURCE}, {obec['dwellingsYear'] - 4}–{obec['dwellingsYear']}",
        },
    ]


# Obec v jednom pohledu: (id, ukazatel, nadpis, popis, jednotka, slova pro růst / pokles u změn; None = srovnání s krajem)
GLANCE = [
    ("births", "birthsChange", "Narozené děti", "změna za poslední 3 roky proti předchozím 3", "%", ("rodí se víc dětí", "rodí se méně dětí")),
    ("seniors", "seniorsShare", "Senioři 65+", "podíl obyvatel", "%", None),
    ("migration", "netMigrationRate", "Stěhování", "saldo ročně na 1 000 obyvatel", "‰", ("víc lidí se přistěhuje", "víc lidí se odstěhuje")),
    ("dwellings", "dwellingsRate", "Výstavba", "nových bytů na 1 000 obyvatel za 5 let", "", None),
]


def glanceVerdict(value, region, words) -> tuple[str, str] | tuple[None, None]:
    """Směr šipky a krátký výrok: u změn podle znaménka obce, u ostatních ukazatelů proti kraji (bez prahů)."""
    if value is None or (words is None and region is None):
        return None, None
    if words:
        return ("up", words[0]) if value > 0 else ("down", words[1]) if value < 0 else ("flat", "beze změny")
    return ("up", "víc než kraj") if value > region else ("down", "méně než kraj") if value < region else ("flat", "stejně jako kraj")


def buildGlance(obec: dict, kraj: dict, cr: dict) -> list[dict]:
    tiles = []
    for id, key, title, description, unit, words in GLANCE:
        direction, verdict = glanceVerdict(obec[key], kraj[key], words)
        tiles.append({"id": id, "title": title, "description": description, "unit": unit, "signed": words is not None,
                      "municipality": obec[key], "region": kraj[key], "country": cr[key], "direction": direction, "verdict": verdict})
    return tiles


def buildTrend(yearly: pd.DataFrame) -> list[dict]:
    table = yearly[yearly.indicator.isin(["population", "births"])].pivot(index="year", columns="indicator", values="value")
    return [{"year": int(year), "population": int(row.population), "births": int(row.births)}
            for year, row in table.dropna().iterrows()]


def buildPyramid(census: pd.DataFrame) -> list[dict]:
    table = census.pivot_table(index="age_from", columns="sex", values="count", aggfunc="sum").fillna(0)
    return [
        {"ageGroup": f"{age}+" if age == table.index.max() else f"{age}–{age + 4}", "male": int(row.M), "female": int(row.F)}
        for age, row in table.iterrows()
    ]
