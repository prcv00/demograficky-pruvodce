import pandas as pd
import pytest
from fastapi.testclient import TestClient

import data_updater
from czech import bornSentence, changeSentence, children, num, plural, signed
from expertRules import evaluateRules
from indicators import buildCards, buildGlance, computeIndicators, glanceVerdict, kindergartenText


def makeYearly(population=1000, growth=0, births=(10, 10, 10, 10, 10, 10), net=0, age0to14=(150, 150),
               age65=200, census=None, dwellings=2, kindergarten=None) -> pd.DataFrame:
    """Syntetická data jednoho území za 2015–2025 (births = posledních 6 let, age0to14 = 2019 a 2025)."""
    rows = []
    for year in range(2015, 2026):
        rows += [(year, "population", population + growth * (year - 2015)), (year, "immigrants", 50 + net), (year, "emigrants", 50)]
        if year < 2025:
            rows.append((year, "dwellings_completed", dwellings))
    rows += [(2020 + i, "births", b) for i, b in enumerate(births)]
    rows += [(2019, "age_0_14", age0to14[0]), (2025, "age_0_14", age0to14[1]), (2025, "age_65_plus", age65)]
    census = census or {"census_population": 1000, "census_age_80_plus": 40, "census_age_3_5": 30, "census_age_6_14": 90}
    rows += [(2021, name, value) for name, value in census.items()]
    if kindergarten:  # (počet mateřských škol, počet dětí v nich) v roce 2024
        rows += [(2024, "kindergartens", kindergarten[0]), (2024, "kindergarten_children", kindergarten[1])]
    return pd.DataFrame(rows, columns=["year", "indicator", "value"])


def testComputeIndicators():
    ind = computeIndicators(makeYearly(population=1000, growth=10, births=(20, 20, 20, 10, 10, 10), net=5,
                                       age0to14=(100, 120), age65=240))
    assert ind["year"] == 2025
    assert ind["population"] == 1100
    assert ind["populationChange10y"] == 10.0
    assert (ind["birthsLast3"], ind["birthsPrevious3"], ind["birthsChange"]) == (30, 60, -50.0)
    assert ind["children0to14Change"] == 20.0
    assert ind["agingIndex"] == 200
    assert ind["seniorsShare"] == 21.8
    assert ind["seniors80Share"] == 4.0
    assert ind["netMigration"] == 25
    assert ind["netMigrationRate"] == pytest.approx(4.6, abs=0.05)  # 25 / (1060+…+1100) * 1000
    assert (ind["dwellingsYear"], ind["dwellings5y"], ind["populationGrowth5y"]) == (2024, 10, 50)


def testMissingHistoryGivesNone():
    """Obec vzniklá nedávno nemá starší údaje – ukazatel je prázdný, výpočet nespadne."""
    yearly = makeYearly()
    yearly = yearly[~((yearly.indicator == "population") & (yearly.year == 2015))]
    ind = computeIndicators(yearly)
    assert ind["populationChange10y"] is None
    assert buildCards(ind, ind, ind)[0]["comparisons"][0]["municipality"] is None


@pytest.mark.parametrize("value, region, words, expected", [
    (-30, -20, ("víc", "méně"), ("down", "méně")),  # u změn rozhoduje znaménko obce
    (5, -1, ("víc", "méně"), ("up", "víc")),
    (0, 3, ("víc", "méně"), ("flat", "beze změny")),
    (13, 20.8, None, ("down", "méně než kraj")),  # u podílů srovnání s krajem
    (20, 18, None, ("up", "víc než kraj")),
    (18, 18, None, ("flat", "stejně jako kraj")),
    (None, 18, None, (None, None)),
])
def testGlanceVerdict(value, region, words, expected):
    assert glanceVerdict(value, region, words) == expected


REGION = computeIndicators(makeYearly(population=100_000, births=(1000,) * 6, net=100, age65=200, dwellings=200))


COUNTRY = REGION


def adviceFor(country=COUNTRY, **kwargs) -> list[dict]:
    return evaluateRules(computeIndicators(makeYearly(**kwargs)), REGION, country)


def adviceIds(**kwargs) -> list[str]:
    return [a["id"] for a in adviceFor(**kwargs)]


def testGlanceTiles():
    tiles = buildGlance(computeIndicators(makeYearly(births=(12, 12, 12, 10, 10, 10), age65=300)), REGION, COUNTRY)
    assert [t["id"] for t in tiles] == ["births", "seniors", "migration", "dwellings"]
    assert (tiles[0]["direction"], tiles[0]["verdict"]) == ("down", "rodí se méně dětí")
    assert (tiles[1]["direction"], tiles[1]["verdict"]) == ("up", "víc než kraj")


def testStableMunicipalityGetsNoAdvice():
    assert adviceIds(births=(10,) * 6, age65=100) == []


def testChildrenDeclining():
    assert adviceIds(births=(12, 12, 12, 10, 10, 10), age65=100) == ["childrenDeclining"]


def testFastGrowthByMigration():
    # kraj: 100/100 000 = 1 ‰ ročně; obec 5/1000 = 5 ‰ (≥ 2× kraj)
    assert "fastGrowth" in adviceIds(net=5, age65=100)
    assert "fastGrowth" not in adviceIds(net=1, age65=100)


def testFastGrowthByChildren():
    assert "fastGrowth" in adviceIds(age0to14=(150, 160), age65=100)


def testAgingFasterThanRegion():
    assert "aging" in adviceIds(age65=300)
    oldest = {"census_population": 1000, "census_age_80_plus": 80, "census_age_3_5": 30, "census_age_6_14": 90}
    assert "aging" in adviceIds(age65=100, census=oldest)


def testSmallMunicipalityCaution():
    assert adviceIds(population=500, age65=60, births=(5,) * 6)[0] == "smallMunicipality"
    assert "smallMunicipality" in adviceIds(births=(3,) * 6, age65=100)


def testSchoolAgeChildrenAboveRegion():
    many = {"census_population": 1000, "census_age_80_plus": 40, "census_age_3_5": 60, "census_age_6_14": 150}
    assert "schoolAgeChildren" in adviceIds(age65=100, census=many)


def testKindergartenText():
    """Rok a počet dětí nestojí vedle sebe („v roce 2024 52 dětí“)."""
    obec = computeIndicators(makeYearly(kindergarten=(1, 52)))
    assert kindergartenText(obec) == "V roce 2024 chodilo do mateřské školy v obci 52 dětí."
    assert kindergartenText(computeIndicators(makeYearly(kindergarten=(1, 3)))) == "V roce 2024 chodily do mateřské školy v obci 3 děti."


def testSmallKindergarten():
    assert "smallKindergarten" in adviceIds(age65=100, kindergarten=(1, 40))
    assert "smallKindergarten" not in adviceIds(age65=100, kindergarten=(1, 60))
    assert "smallKindergarten" not in adviceIds(age65=100, kindergarten=(0, 0))


def testInfrastructureCatchUpAfterFastGrowth():
    # kraj za 10 let +0 %, obec +10 % (≥ 2× kraj)
    assert "infrastructureCatchUp" in adviceIds(growth=10, age65=100)


def testPopulationDeclineBelowRegion():
    ids = adviceIds(population=2000, growth=-10, age65=200, age0to14=(300, 300))
    assert "populationDecline" in ids and "infrastructureCatchUp" not in ids


def testDwellingsWithoutGrowth():
    # kraj 10 bytů na 1 000 obyvatel za 5 let, obec 25 a obyvatel ubývá
    item = next(a for a in adviceFor(population=2000, age65=200, age0to14=(300, 300), dwellings=5, growth=-5) if a["id"] == "dwellingsWithoutGrowth")
    assert "Počet obyvatel za stejné období klesl o 25." in item["reason"]
    assert "dwellingsWithoutGrowth" not in adviceIds(age65=100, dwellings=5)  # obyvatel neubývá
    assert "dwellingsWithoutGrowth" not in adviceIds(age65=100, dwellings=5, growth=10)


def testCooperationForSmallMunicipality():
    assert "cooperation" in adviceIds(population=500, age65=50)


def testAdviceHasCitation():
    for item in adviceFor(growth=10, age65=300, births=(12, 12, 12, 10, 10, 10), kindergarten=(1, 40)):
        assert item["citation"] and item["text"] and item["reason"]


def testSmallMunicipalityShowsOnlyCautionCooperationAndHints():
    """Obec pod prahem: upozornění, spolupráce a souhrnná karta – žádná samostatná procentní doporučení."""
    advice = adviceFor(population=55, growth=1, age65=20, age0to14=(5, 10), births=(1, 1, 1, 0, 0, 0))
    assert [a["id"] for a in advice] == ["smallMunicipality", "cooperation", "dataHints"]
    assert "%" not in advice[2]["text"] and "Narozených dětí ubývá" in advice[2]["text"]


def testSmallMunicipalityWithoutHints():
    assert adviceIds(population=500, age65=60, births=(5,) * 6) == ["smallMunicipality", "cooperation"]


def testAgingOnlyAboveRegionIsSimilar():
    older = computeIndicators(makeYearly(population=10_000_000, age65=300))  # ČR starší než obec i kraj
    advice = adviceFor(country=older, age65=250)
    assert [(a["id"], a["kind"]) for a in advice] == [("agingSimilar", "info")]
    assert "aging" in adviceIds(age65=300)


def testAgingWithoutChildren():
    """Obec bez dětí nemá index stáří; pravidlo stojí jen na podílu 80+."""
    oldest = {"census_population": 1000, "census_age_80_plus": 80, "census_age_3_5": 0, "census_age_6_14": 0}
    advice = next(a for a in adviceFor(population=2000, age0to14=(0, 0), census=oldest) if a["id"] == "aging")
    assert advice["reason"].startswith("Lidé nad 80 let tvoří 8 %")


@pytest.mark.parametrize("n, expected", [(0, "0 dětí"), (1, "1 dítě"), (2, "2 děti"), (4, "4 děti"), (5, "5 dětí"),
                                         (21, "21 dětí"), (1500, "1 500 dětí")])
def testChildrenDeclension(n, expected):
    assert children(n) == expected


def testPluralSentences():
    assert bornSentence(1, " v obci") == "se v obci narodilo 1 dítě"
    assert bornSentence(3) == "se narodily 3 děti"
    assert bornSentence(0) == "se narodilo 0 dětí"
    assert plural(2.5, "člověka", "lidi", "lidí") == "lidí"
    assert changeSentence("Počet obyvatel", -166) == "Počet obyvatel klesl o 166"
    assert changeSentence("Počet obyvatel", 12) == "Počet obyvatel vzrostl o 12"
    assert changeSentence("Počet obyvatel", 0) == "Počet obyvatel se nezměnil"


def testMinusSign():
    """Záporná čísla vždy se znakem minus U+2212, kladná se „+“."""
    assert num(-1.9) == "\u22121,9" and num(-1500) == "\u22121 500"
    assert signed(4.7) == "+4,7" and signed(-15.6) == "\u221215,6" and signed(0) == "0"


def testSmallMunicipalityHintsAreSpecific():
    hints = lambda **kw: next(a for a in adviceFor(population=500, age65=60, births=(5,) * 6, **kw) if a["id"] == "dataHints")["text"]
    onlyChildren = hints(age0to14=(50, 60))
    assert "Přibývá dětí do 15 let." in onlyChildren and "stěhují" not in onlyChildren
    assert "Lidé se do obce spíš stěhují, než odcházejí." in hints(net=5)  # 10 ‰ ročně proti 1 ‰ v kraji
    assert "Přibývá dětí" not in hints(net=5)


def testMigrationSentence():
    reason = next(a for a in adviceFor(net=5, age65=100) if a["id"] == "fastGrowth")["reason"]
    assert reason.startswith("Do obce se ročně přistěhuje o 5 lidí na 1 000 obyvatel víc, než se z ní odstěhuje (kraj: 1).")


@pytest.fixture
def client(tmp_path, monkeypatch):
    territory = pd.DataFrame([
        {"code": "111111", "name": "Malá Ves", "district": "Okres", "region_code": "CZ099", "region_name": "Kraj", "level": "obec"},
        {"code": "CZ099", "name": "Kraj", "level": "kraj"},
        {"code": "CZ", "name": "Česko", "level": "stat"},
    ])
    yearly = pd.concat([makeYearly(population=p).assign(territory_code=c) for c, p in [("111111", 500), ("CZ099", 9e4), ("CZ", 1e6)]])
    census = pd.DataFrame([("111111", age, sex, 10) for age in range(0, 90, 5) for sex in "MF"],
                          columns=["territory_code", "age_from", "sex", "count"])
    dbPath = tmp_path / "test.db"
    data_updater.saveToDb({"territory": territory, "yearly_stat": yearly, "census_age": census}, dbPath)
    monkeypatch.setattr("main.DB_PATH", dbPath)
    import main
    main.municipalities.cache_clear()
    return TestClient(main.app)


@pytest.mark.parametrize("q", ["Malá", "malá", "mala ves"])
def testSearchIgnoresCaseAndDiacritics(client, q):
    assert client.get("/api/municipalities", params={"q": q}).json() == [{"code": "111111", "name": "Malá Ves", "district": "Okres"}]


def testMunicipalityDetail(client):
    detail = client.get("/api/municipality/111111").json()
    assert detail["regionName"] == "Kraj"
    assert len(detail["glance"]) == 4 and len(detail["cards"]) == 7 and len(detail["pyramid"]) == 18 and len(detail["trend"]) == 6
    assert detail["advice"][0]["id"] == "smallMunicipality"


def testUnknownMunicipality(client):
    assert client.get("/api/municipality/999999").status_code == 404


def testStaticExport(client, tmp_path):
    import json
    from export_static import export

    assert export(tmp_path) == 1
    assert json.loads((tmp_path / "municipalities.json").read_text())[0]["key"] == "mala ves"
    assert json.loads((tmp_path / "obec" / "111111.json").read_text()) == client.get("/api/municipality/111111").json()
