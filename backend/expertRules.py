"""
Expertní systém: rady pro starostu podle rešerše.

Každé pravidlo = podmínka (jen relativní: vůči kraji, nebo směr vývoje) -> 1–2 věty -> citace (stránka Zdroje).
Pravidlo je funkce (obec, kraj) -> rada | None; nové pravidlo stačí připsat do seznamu RULES.
"""

# Autorská volba (zdroje práh nedávají): kdy je obec "malá" a čísla mohou výrazně kolísat.
SMALL_POPULATION = 1000
SMALL_EVENTS = 30          # narození za poslední 3 roky
# Autorská volba: "výrazně nad krajem" = aspoň dvojnásobek hodnoty kraje (saldo stěhování, růst obyvatel).
ABOVE_REGION_FACTOR = 2
# Ze zdroje (Šrámková, 2026, s. 3): nejcitlivější jsou školky do 24 dětí (1 třída) a s 25–48 dětmi (2 třídy).
# Počítá se s dětmi v mateřských školách v obci (Databáze MOS).
SMALL_KINDERGARTEN = 48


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
    migrationHigh = rate is not None and rate > 0 and rate >= ABOVE_REGION_FACTOR * regionRate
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


def schoolAgeChildrenRule(obec: dict, kraj: dict) -> dict | None:
    share, regionShare = obec["schoolAgeShare"], kraj["schoolAgeShare"]
    if share is None or share <= regionShare:
        return None
    return advice(
        "schoolAgeChildren", "advice", "Hodně dětí ve věku školky a školy",
        f"Děti ve věku 3–14 let tvořily při Sčítání 2021 {num(share)} % obyvatel obce (kraj: {num(regionShare)} %).",
        "Zpřesněte skutečné kapacity školky a školy. V příměstských obcích místa chybějí a kapacity prvního stupně "
        "v okolí Prahy a Brna nestačí ani pro spádové děti.",
        "Šrámková, 2026, s. 2, 4, 6",
    )


def smallKindergartenRule(obec: dict, kraj: dict) -> dict | None:
    children = obec["kindergartenChildren"]
    if not obec["kindergartens"] or children is None or children > SMALL_KINDERGARTEN:
        return None
    return advice(
        "smallKindergarten", "advice", "Malá školka je citlivá na každé dítě",
        f"Do mateřské školy v obci chodilo v roce {obec['kindergartenYear']} {children:.0f} dětí – zhruba jedna až dvě třídy.",
        "U takto malých školek může pár dětí navíc znamenat přístavbu a pár dětí méně dotování poloprázdného provozu "
        "nebo v krajním případě zavření školky. Plánujte podle počtu dětí narozených v obci za poslední tři roky.",
        "Šrámková, 2026, s. 1, 3",
    )


def infrastructureCatchUpRule(obec: dict, kraj: dict) -> dict | None:
    change, regionChange = obec["populationChange10y"], kraj["populationChange10y"]
    if change is None or change <= 0 or change < ABOVE_REGION_FACTOR * regionChange:
        return None
    return advice(
        "infrastructureCatchUp", "advice", "Vybavenost musí držet krok s výstavbou",
        f"Za 10 let obyvatel přibylo o {num(change)} % (kraj: {num(regionChange)} %).",
        "Prověřte, zda škola, školka, silnice, voda a čistírna odpadních vod stačí pro nové obyvatele – dohánět vybavenost "
        "dodatečně stojí obec nemalé peníze. Líbeznice znaly odhad počtu obyvatel dřív, než povolily výstavbu, a vyhradily "
        "místo pro školku a školu; v Moravanech přibývaly domy rychleji než školy a služby.",
        "Jirásek, 2025, s. 10–12",
    )


def populationDeclineRule(obec: dict, kraj: dict) -> dict | None:
    change, regionChange = obec["populationChange10y"], kraj["populationChange10y"]
    if change is None or change >= 0 or change >= regionChange:
        return None
    return advice(
        "populationDecline", "advice", "Obyvatel ubývá rychleji než v kraji",
        f"Za 10 let obyvatel ubylo o {num(abs(change))} % (kraj: {num(regionChange)} %).",
        "Zavření školy či školky může vést k odchodu mladých rodin – škola bývá kulturním centrem obce. Než o něm obec "
        "rozhodne, může zvážit spolupráci s okolními obcemi a změny ve škole i v rozvoji obce vysvětlovat občanům včas a otevřeně.",
        "Šrámková, 2026, s. 3–4, 6; Jirásek, 2025, s. 12",
    )


def dwellingsWithoutGrowthRule(obec: dict, kraj: dict) -> dict | None:
    rate, growth = obec["dwellingsRate"], obec["populationGrowth5y"]
    if not obec["dwellings5y"] or rate is None or rate <= kraj["dwellingsRate"] or growth is None or growth > 0:
        return None
    y = obec["dwellingsYear"]
    return advice(
        "dwellingsWithoutGrowth", "advice", "Staví se, ale obyvatel nepřibývá",
        f"V letech {y - 4}–{y} se dokončilo {obec['dwellings5y']:.0f} bytů ({num(rate)} na 1 000 obyvatel, kraj: {num(kraj['dwellingsRate'])}), "
        f"počet obyvatel se přitom změnil o {growth:.0f}.",
        "Předimenzované zastavitelné plochy jsou rizikem pro udržitelný rozvoj obce. Sledujte, zda obec neroste plochou "
        "rychleji než počtem obyvatel – to měří i ukazatel cílů udržitelného rozvoje 11.3.1.",
        "Jirásek, 2025, s. 12; UN-Habitat, 2025",
    )


def cooperationRule(obec: dict, kraj: dict) -> dict | None:
    if obec["population"] >= SMALL_POPULATION:
        return None
    return advice(
        "cooperation", "advice", "Plánujte společně s okolními obcemi",
        f"Obec má {obec['population']:.0f} obyvatel.",
        "Odhad vývoje pro širší území je spolehlivější než pro malou obec, zvlášť v dopravně propojené lokalitě. "
        "Pro školy existuje několik modelů spolupráce obcí, od samostatného zřizovatele po svazkové školy.",
        "Šrámková, 2026, s. 6; Gargulák, 2025, snímek 16",
    )


RULES = [
    smallMunicipalityRule, childrenDecliningRule, schoolAgeChildrenRule, smallKindergartenRule, fastGrowthRule,
    infrastructureCatchUpRule, populationDeclineRule, agingRule, dwellingsWithoutGrowthRule, cooperationRule,
]


def evaluateRules(obec: dict, kraj: dict) -> list[dict]:
    return [result for rule in RULES if (result := rule(obec, kraj))]
