"""
Expertní systém: rady pro starostu podle rešerše.

Každé pravidlo = podmínka (jen relativní: vůči kraji, nebo směr vývoje) -> 1–2 věty -> citace (stránka Zdroje).
Pravidlo je funkce (obec, kraj) -> rada | None; nové pravidlo stačí připsat do seznamu RULES.
"""

# Autorská volba (zdroje práh nedávají): kdy je obec "malá" a čísla mohou výrazně kolísat.
SMALL_POPULATION = 1000
SMALL_EVENTS = 30          # narození za poslední 3 roky
# Autorská volba: "výrazně nad krajem" = roční saldo stěhování na 1 000 obyvatel aspoň dvojnásobné proti kraji.
MIGRATION_FACTOR = 2


def advice(id: str, kind: str, title: str, reason: str, text: str, citation: str) -> dict:
    """kind: 'advice' (rada) | 'caution' (upozornění na nejistotu)"""
    return {"id": id, "kind": kind, "title": title, "reason": reason, "text": text, "citation": citation}


def num(value: float) -> str:
    return f"{value:.1f}".replace(".", ",").replace(",0", "")


def childrenDecliningRule(obec: dict, kraj: dict) -> dict | None:
    # Pokles dětí 3–5 let za obce sledovat nelze (věk po jednotlivých letech je jen ze Sčítání 2021),
    # proto podmínka stojí na počtu narozených.
    if obec["birthsLast3"] is None or obec["birthsPrevious3"] is None or obec["birthsLast3"] >= obec["birthsPrevious3"]:
        return None
    y = obec["year"]
    return advice(
        "childrenDeclining", "advice", "Dětí ubývá",
        f"Za roky {y - 2}–{y} se v obci narodilo {obec['birthsLast3']:.0f} dětí, v letech {y - 5}–{y - 3} to bylo {obec['birthsPrevious3']:.0f}.",
        "Plánujte kapacity školky a školy podle počtu dětí narozených v obci za poslední tři roky. Při úbytku dětí "
        "zvažte víceúčelové využití budov (komunitní centrum, služby pro seniory) a spolupráci s okolními obcemi.",
        "Šrámková, 2026, s. 1, 6",
    )


def fastGrowthRule(obec: dict, kraj: dict) -> dict | None:
    rate, regionRate = obec["netMigrationRate"], kraj["netMigrationRate"]
    migrationHigh = rate is not None and rate > 0 and rate >= MIGRATION_FACTOR * regionRate
    childrenGrowing = (obec["children0to14Change"] or 0) > 0
    if not (migrationHigh or childrenGrowing):
        return None
    reasons = []
    if migrationHigh:
        reasons.append(f"ročně se do obce přistěhuje o {num(rate)} lidí na 1 000 obyvatel víc, než odejde (kraj: {num(regionRate)})")
    if childrenGrowing:
        reasons.append(f"počet dětí do 15 let od roku 2019 vzrostl o {num(obec['children0to14Change'])} %")
    return advice(
        "fastGrowth", "advice", "Obyvatel rychle přibývá",
        "V obci " + " a ".join(reasons) + ".",
        "Než obec rozšíří zastavitelné plochy, vyplatí se nechat si zpracovat prognózu vývoje obyvatel a v územním plánu "
        "vyhradit místo pro školku, školu a další vybavenost. Developeři se mohou na infrastruktuře podílet, např. přes plánovací smlouvy.",
        "Jirásek, 2025, s. 10, 12, 15",
    )


def agingRule(obec: dict, kraj: dict) -> dict | None:
    agingHigher = obec["agingIndex"] is not None and obec["agingIndex"] > kraj["agingIndex"]
    oldestHigher = obec["seniors80Share"] is not None and obec["seniors80Share"] > kraj["seniors80Share"]
    if not (agingHigher or oldestHigher):
        return None
    reasons = []
    if agingHigher:
        reasons.append(f"na 100 dětí připadá {obec['agingIndex']:.0f} seniorů (kraj: {kraj['agingIndex']:.0f})")
    if oldestHigher:
        reasons.append(f"lidé nad 80 let tvoří {num(obec['seniors80Share'])} % obyvatel (kraj: {num(kraj['seniors80Share'])} %)")
    return advice(
        "aging", "advice", "Obec stárne rychleji než kraj",
        "V obci " + " a ".join(reasons) + ".",
        "Zaměřte se na oblasti, které obec přímo ovlivní: dopravu, bydlení, venkovní prostory a komunitní podporu. "
        "Nejrychleji přibývá lidí nad 80 let.",
        "World Health Organization, 2007, s. 1; Český statistický úřad, 2023, s. 16",
    )


def smallMunicipalityRule(obec: dict, kraj: dict) -> dict | None:
    if obec["population"] >= SMALL_POPULATION and (obec["birthsLast3"] or 0) >= SMALL_EVENTS:
        return None
    return advice(
        "smallMunicipality", "caution", "Malá čísla – pozor na výklad",
        f"Obec má {obec['population']:.0f} obyvatel a za poslední tři roky v ní přišlo na svět {obec['birthsLast3'] or 0:.0f} dětí.",
        "Malá čísla mohou z roku na rok výrazně kolísat. Spolehlivější obrázek dá pohled na víc let a na okolní obce.",
        "Jirásek, 2025, s. 5; Šrámková, 2026, s. 1, 6",
    )


RULES = [smallMunicipalityRule, childrenDecliningRule, fastGrowthRule, agingRule]


def evaluateRules(obec: dict, kraj: dict) -> list[dict]:
    return [result for rule in RULES if (result := rule(obec, kraj))]
