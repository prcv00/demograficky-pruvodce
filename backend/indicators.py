"""Výpočet demografických ukazatelů z dat jedné obce (DataFrame tabulky `population`)."""
import pandas as pd


def sumAges(df: pd.DataFrame, ageFrom: int, ageTo: int = 200) -> int:
    """Součet obyvatel ve věku <ageFrom, ageTo)."""
    return int(df.loc[(df.age_from >= ageFrom) & (df.age_from < ageTo), "count"].sum())


def percentChange(old: int, new: int) -> float:
    return round((new - old) / old * 100, 1) if old else 0.0


def computeIndicators(df: pd.DataFrame) -> dict:
    lastYear, firstYear = df.year.max(), df.year.min()
    now, before = df[df.year == lastYear], df[df.year == firstYear]

    total = sumAges(now, 0)
    children = sumAges(now, 0, 15)
    seniors = sumAges(now, 65)

    return {
        "year": int(lastYear),
        "compareYear": int(firstYear),
        "totalPopulation": total,
        "childrenShare": round(children / total * 100, 1),
        "seniorsShare": round(seniors / total * 100, 1),
        "agingIndex": round(seniors / children * 100) if children else None,  # senioři na 100 dětí
        "preschoolChange": percentChange(sumAges(before, 0, 5), sumAges(now, 0, 5)),
        "schoolAgeChange": percentChange(sumAges(before, 5, 15), sumAges(now, 5, 15)),
    }


def buildPyramid(df: pd.DataFrame) -> list[dict]:
    now = df[df.year == df.year.max()]
    table = now.pivot_table(index="age_from", columns="sex", values="count", aggfunc="sum").fillna(0)
    return [
        {"ageGroup": f"{age}+" if age == table.index.max() else f"{age}–{age + 4}", "male": int(row.M), "female": int(row.F)}
        for age, row in table.iterrows()
    ]
