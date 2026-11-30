"""
Expertní systém: rady pro starostu podle rešerše.

Každé pravidlo = podmínka (jen relativní: vůči kraji / ČR, nebo směr vývoje) -> 1–2 věty -> citace (stránka Zdroje).
Pravidlo je funkce (obec, kraj, cr) -> rada | None; nové pravidlo stačí připsat do seznamu RULES a do HINTS.

U malé obce se rady odvozené z procent a podílů nezobrazují samostatně (malá čísla kolísají): obec dostane
upozornění, radu o spolupráci s okolními obcemi a jednu souhrnnou kartu se směry vývoje.
"""
from czech import bornSentence, changeSentence, children, countWord, num, plural, signed

# Autorská volba (zdroje práh nedávají): kdy je obec "malá" a čísla mohou výrazně kolísat.
SMALL_POPULATION = 1000
SMALL_EVENTS = 30          # narození za poslední 3 roky
# Autorská volba: "výrazně nad krajem" = aspoň dvojnásobek hodnoty kraje (saldo stěhování, růst obyvatel).
ABOVE_REGION_FACTOR = 2
# Ze zdroje (Šrámková, 2026, s. 3): nejcitlivější jsou školky do 24 dětí (1 třída) a s 25–48 dětmi (2 třídy).
# Počítá se s dětmi v mateřských školách v obci (Databáze MOS).
SMALL_KINDERGARTEN = 48

# Krátké směry vývoje pro souhrnnou kartu u malých obcí (bez procent); fastGrowth řeší growthHints
HINTS = {
    "childrenDeclining": "Narozených dětí ubývá.",
    "schoolAgeChildren": "Dětí ve věku školky a školy je víc než v kraji.",
    "smallKindergarten": "Školka v obci je malá.",
    "infrastructureCatchUp": "Za 10 let obyvatel přibylo výrazně víc než v kraji.",
    "populationDecline": "Obyvatel ubývá rychleji než v kraji.",
    "aging": "Obec je starší než kraj i Česko.",
    "agingSimilar": "Obec stárne podobně jako kraj.",
    "dwellingsWithoutGrowth": "Staví se víc bytů než v kraji, ale obyvatel ubývá.",
}


def advice(id: str, kind: str, title: str, reason: str, text: str = "", citation: str | None = None) -> dict:
    """kind: 'advice' (rada) | 'caution' (upozornění) | 'info' (bez doporučení) | 'hint' (souhrn u malé obce)"""
    return {"id": id, "kind": kind, "title": title, "reason": reason, "text": text, "citation": citation}


def inhabitants(n: float) -> str:
    return countWord(n, "obyvatele", "obyvatele", "obyvatel")


def isSmall(obec: dict) -> bool:
    return obec["population"] < SMALL_POPULATION or (obec["birthsLast3"] or 0) < SMALL_EVENTS


def childrenDecliningRule(obec: dict, kraj: dict, cr: dict) -> dict | None:
    # Pokles dětí 3–5 let za obce sledovat nelze (věk po jednotlivých letech je jen ze Sčítání 2021),
    # proto podmínka stojí na počtu narozených.
    last, previous = obec["birthsLast3"], obec["birthsPrevious3"]
    if last is None or previous is None or last >= previous:
        return None
    y = obec["year"]
    return advice(
        "childrenDeclining", "advice", "Dětí ubývá",
        f"V letech {y - 2}–{y} {bornSentence(last, ' v obci')}, v letech {y - 5}–{y - 3} "
        f"{plural(previous, 'to bylo', 'to byly', 'to bylo')} {children(previous)}.",
        "Plánujte kapacity školky a školy podle počtu dětí narozených v obci za poslední tři roky. Při úbytku dětí "
        "zvažte víceúčelové využití budov (komunitní centrum, služby pro seniory) a spolupráci s okolními obcemi.",
        "Šrámková, 2026, s. 1, 6",
    )


def schoolAgeChildrenRule(obec: dict, kraj: dict, cr: dict) -> dict | None:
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


def smallKindergartenRule(obec: dict, kraj: dict, cr: dict) -> dict | None:
    n = obec["kindergartenChildren"]
    if not obec["kindergartens"] or n is None or n > SMALL_KINDERGARTEN:
        return None
    return advice(
        "smallKindergarten", "advice", "Malá školka je citlivá na každé dítě",
        f"Do mateřské školy v obci chodil{plural(n, 'o', 'y', 'o')} v roce {obec['kindergartenYear']} {children(n)} "
        "– zhruba jedna až dvě třídy.",
        "U takto malých školek může pár dětí navíc znamenat přístavbu a pár dětí méně dotování poloprázdného provozu "
        "nebo v krajním případě zavření školky. Plánujte podle počtu dětí narozených v obci za poslední tři roky.",
        "Šrámková, 2026, s. 1, 3",
    )


def fastGrowthRule(obec: dict, kraj: dict, cr: dict) -> dict | None:
    rate, regionRate = obec["netMigrationRate"], kraj["netMigrationRate"]
    migrationHigh = rate is not None and rate > 0 and rate >= ABOVE_REGION_FACTOR * regionRate
    childrenGrowing = (obec["children0to14Change"] or 0) > 0
    if not (migrationHigh or childrenGrowing):
        return None
    reasons = []
    if migrationHigh:
        reasons.append(f"Do obce se ročně přistěhuje o {countWord(rate, 'člověka', 'lidi', 'lidí')} na 1 000 obyvatel víc, "
                       f"než se z ní odstěhuje (kraj: {num(regionRate)}).")
    if childrenGrowing:
        reasons.append(f"Počet dětí do 15 let od roku 2019 vzrostl o {num(obec['children0to14Change'])} %.")
    return advice(
        "fastGrowth", "advice", "Obyvatel rychle přibývá", " ".join(reasons),
        "Než obec rozšíří zastavitelné plochy, vyplatí se nechat si zpracovat prognózu vývoje obyvatel a v územním plánu "
        "vyhradit místo pro školku, školu a další vybavenost. Developeři se mohou na infrastruktuře podílet, např. přes plánovací smlouvy.",
        "Jirásek, 2025, s. 10, 12, 15",
    )


def infrastructureCatchUpRule(obec: dict, kraj: dict, cr: dict) -> dict | None:
    change, regionChange = obec["populationChange10y"], kraj["populationChange10y"]
    if change is None or change <= 0 or change < ABOVE_REGION_FACTOR * regionChange:
        return None
    return advice(
        "infrastructureCatchUp", "advice", "Vybavenost musí držet krok s výstavbou",
        f"Za 10 let obyvatel přibylo o {num(change)} % (kraj: {signed(regionChange)} %).",
        "Prověřte, zda škola, školka, silnice, voda a čistírna odpadních vod stačí pro nové obyvatele – dohánět vybavenost "
        "dodatečně stojí obec nemalé peníze. Líbeznice znaly odhad počtu obyvatel dřív, než povolily výstavbu, a vyhradily "
        "místo pro školku a školu; v Moravanech přibývaly domy rychleji než školy a služby.",
        "Jirásek, 2025, s. 10–12",
    )


def populationDeclineRule(obec: dict, kraj: dict, cr: dict) -> dict | None:
    change, regionChange = obec["populationChange10y"], kraj["populationChange10y"]
    if change is None or change >= 0 or change >= regionChange:
        return None
    return advice(
        "populationDecline", "advice", "Obyvatel ubývá rychleji než v kraji",
        f"Za 10 let obyvatel ubylo o {num(abs(change))} % (kraj: {signed(regionChange)} %).",
        "Zavření školy či školky může vést k odchodu mladých rodin – škola bývá kulturním centrem obce. Než o něm obec "
        "rozhodne, může zvážit spolupráci s okolními obcemi a změny ve škole i v rozvoji obce vysvětlovat občanům včas a otevřeně.",
        "Šrámková, 2026, s. 3–4, 6; Jirásek, 2025, s. 12",
    )


def agingRule(obec: dict, kraj: dict, cr: dict) -> dict | None:
    def above(key, territory):
        return obec[key] is not None and obec[key] > territory[key]

    if not (above("agingIndex", kraj) or above("seniors80Share", kraj)):
        return None
    index, reasons = obec["agingIndex"], []
    if index is not None:  # obec bez dětí index stáří nemá
        reasons.append(f"Na 100 dětí v obci {plural(index, 'připadá', 'připadají', 'připadá')} "
                       f"{countWord(index, 'senior', 'senioři', 'seniorů')} (kraj: {num(kraj['agingIndex'])}, ČR: {num(cr['agingIndex'])}).")
    if obec["seniors80Share"] is not None:
        reasons.append(f"Lidé nad 80 let tvoří {num(obec['seniors80Share'])} % obyvatel "
                       f"(kraj: {num(kraj['seniors80Share'])} %, ČR: {num(cr['seniors80Share'])} %).")
    aboveBoth = any(above(key, kraj) and above(key, cr) for key in ("agingIndex", "seniors80Share"))
    if not aboveBoth:
        # Nad krajem, ale ne zároveň nad ČR: rozdíl je malý, doporučení nezobrazujeme.
        return advice("agingSimilar", "info", "Obec stárne podobně jako kraj", " ".join(reasons))
    return advice(
        "aging", "advice", "Obec stárne rychleji než kraj", " ".join(reasons),
        "Zaměřte se na oblasti, které obec přímo ovlivní: dopravu, bydlení, venkovní prostory a komunitní podporu. "
        "Nejrychleji přibývá lidí nad 80 let.",
        "World Health Organization, 2007, s. 1; Český statistický úřad, 2023, s. 16",
    )


def dwellingsWithoutGrowthRule(obec: dict, kraj: dict, cr: dict) -> dict | None:
    n, rate, growth = obec["dwellings5y"], obec["dwellingsRate"], obec["populationGrowth5y"]
    if not n or rate is None or rate <= kraj["dwellingsRate"] or growth is None or growth >= 0:
        return None
    y = obec["dwellingsYear"]
    return advice(
        "dwellingsWithoutGrowth", "advice", "Odpovídá výstavba vývoji obyvatel?",
        f"V letech {y - 4}–{y} se dokončil{plural(n, 'o', 'y', 'o')} {countWord(n, 'byt', 'byty', 'bytů')} "
        f"({num(rate)} na 1 000 obyvatel, kraj: {num(kraj['dwellingsRate'])}). "
        f"{changeSentence('Počet obyvatel za stejné období', growth)}.",
        "V obci se staví víc bytů než v kraji, přitom obyvatel ubývá. Vyplatí se ověřit, zda rozsah ploch pro výstavbu "
        "v územním plánu odpovídá očekávanému vývoji obyvatel. Ukazatel cílů udržitelného rozvoje 11.3.1 porovnává "
        "růst zastavěné plochy s růstem počtu obyvatel.",
        "Jirásek, 2025, s. 12; UN-Habitat, 2025",
    )


RULES = [
    childrenDecliningRule, schoolAgeChildrenRule, smallKindergartenRule, fastGrowthRule,
    infrastructureCatchUpRule, populationDeclineRule, agingRule, dwellingsWithoutGrowthRule,
]


def smallMunicipalityAdvice(obec: dict) -> list[dict]:
    """Malá obec: upozornění na nejistotu a spolupráce s okolními obcemi jako hlavní doporučení."""
    births = obec["birthsLast3"] or 0
    return [
        advice(
            "smallMunicipality", "caution", "Malá čísla – pozor na výklad",
            f"Obec má {inhabitants(obec['population'])} a za poslední tři roky {bornSentence(births, ' v ní')}.",
            "Malá čísla mohou z roku na rok výrazně kolísat. Spolehlivější obrázek dá pohled na víc let a na okolní obce.",
            "Jirásek, 2025, s. 5; Šrámková, 2026, s. 1, 6",
        ),
        advice(
            "cooperation", "advice", "Plánujte společně s okolními obcemi",
            f"Obec má {inhabitants(obec['population'])}.",
            "Odhad vývoje pro širší území je spolehlivější než pro malou obec, zvlášť v dopravně propojené lokalitě. "
            "PAQ Research popisuje šest možností řešení správy škol, od samostatného zřizovatele po svazkové školy "
            "a společenství obcí.",
            "Šrámková, 2026, s. 6; Gargulák, 2025, snímek 16",
        ),
    ]


def growthHints(obec: dict, kraj: dict) -> list[str]:
    """Jen to, co pro obec skutečně platí, každé zvlášť."""
    hints = []
    if (obec["children0to14Change"] or 0) > 0:
        hints.append("Přibývá dětí do 15 let.")
    rate = obec["netMigrationRate"]
    if rate is not None and rate > 0 and rate > kraj["netMigrationRate"]:
        hints.append("Lidé se do obce spíš stěhují, než odcházejí.")
    return hints


def hintsAdvice(results: list[dict], obec: dict, kraj: dict) -> list[dict]:
    """Souhrnná karta pro malou obec: jen směry vývoje, bez procent."""
    hints = [HINTS[r["id"]] for r in results if r["id"] != "fastGrowth"] + growthHints(obec, kraj)
    if not hints:
        return []
    return [advice(
        "dataHints", "hint", "Data naznačují",
        "U malých čísel berte tyto směry jen orientačně:",
        " ".join(hints),
        "Jirásek, 2025, s. 5",
    )]


def evaluateRules(obec: dict, kraj: dict, cr: dict) -> list[dict]:
    results = [result for rule in RULES if (result := rule(obec, kraj, cr))]
    if isSmall(obec):
        return smallMunicipalityAdvice(obec) + hintsAdvice(results, obec, kraj)
    return results
