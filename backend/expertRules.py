"""
Expertní systém: sada pravidel nad demografickými ukazateli obce.

Jak přidat pravidlo:
  1. napište funkci, která přijme dict ukazatelů (viz indicators.computeIndicators)
     a vrátí doporučení přes `advice(...)`, nebo None, pokud se jí obec netýká,
  2. přidejte ji do seznamu RULES na konci souboru.

Prahové hodnoty jsou na začátku souboru, aby šly snadno doladit podle rešerše.
"""

AGING_INDEX_HIGH = 150      # senioři na 100 dětí
AGING_INDEX_WARNING = 120
PRESCHOOL_GROWTH = 10       # % růst dětí 0–4 let za sledované období
SCHOOL_AGE_GROWTH = 10      # % růst dětí 5–14 let
CHILDREN_DECLINE = -10      # % pokles dětí


def fmt(number: float) -> str:
    """České formátování čísla v textu rady (desetinná čárka)."""
    return str(number).replace(".", ",")


def advice(id: str, severity: str, title: str, text: str) -> dict:
    """severity: 'critical' | 'warning' | 'info'"""
    return {"id": id, "severity": severity, "title": title, "text": text}


def agingRule(ind: dict) -> dict | None:
    index = ind["agingIndex"]
    if index is None or index < AGING_INDEX_WARNING:
        return None
    severity = "critical" if index >= AGING_INDEX_HIGH else "warning"
    return advice(
        "aging", severity, "Stárnoucí populace",
        f"Na 100 dětí připadá {index} seniorů (65+), senioři tvoří {fmt(ind['seniorsShare'])} % obyvatel. "
        "Plánujte kapacity sociálních služeb, pečovatelské služby a bezbariérovost veřejného prostoru.",
    )


def preschoolCapacityRule(ind: dict) -> dict | None:
    change = ind["preschoolChange"]
    if change >= PRESCHOOL_GROWTH:
        return advice(
            "preschoolGrowth", "warning", "Rostoucí počet předškoláků",
            f"Počet dětí do 5 let vzrostl od roku {ind['compareYear']} o {fmt(change)} %. "
            "Prověřte kapacity mateřských škol – za 1–5 let poroste i poptávka po místech v ZŠ.",
        )
    if change <= CHILDREN_DECLINE:
        return advice(
            "preschoolDecline", "info", "Ubývá předškoláků",
            f"Počet dětí do 5 let klesl o {fmt(abs(change))} %. Zvažte sdílení kapacit MŠ s okolními obcemi "
            "a využití uvolněných prostor (např. pro seniory).",
        )
    return None


def schoolCapacityRule(ind: dict) -> dict | None:
    change = ind["schoolAgeChange"]
    if change >= SCHOOL_AGE_GROWTH:
        return advice(
            "schoolGrowth", "warning", "Tlak na kapacity základních škol",
            f"Počet dětí ve věku 5–14 let vzrostl o {fmt(change)} %. "
            "Zvažte rozšíření ZŠ nebo spolupráci se spádovými obcemi.",
        )
    return None


RULES = [agingRule, preschoolCapacityRule, schoolCapacityRule]


def evaluateRules(ind: dict) -> list[dict]:
    return [result for rule in RULES if (result := rule(ind))]
