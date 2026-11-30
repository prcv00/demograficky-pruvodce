"""Česká čísla v automatických větách: formát a skloňování podle počtu."""


MINUS = "\u2212"  # typografický znak minus (−), ne spojovník


def num(value: float) -> str:
    """12.0 -> '12', 12.5 -> '12,5', 1500 -> '1 500', -1.9 -> '−1,9'"""
    text = f"{value:,.1f}".replace(",", " ").replace(".", ",").replace("-", MINUS)
    return text[:-2] if text.endswith(",0") else text


def signed(value: float) -> str:
    """Se znaménkem: 4.7 -> '+4,7', -1.9 -> '−1,9', 0 -> '0'"""
    return ("+" if value > 0 else "") + num(value)


def plural(n: float, one: str, few: str, many: str) -> str:
    """Tvar podle počtu: 1 -> one, 2–4 -> few, jinak (0, 5+, desetinná čísla) many."""
    if n == 1:
        return one
    if n in (2, 3, 4):
        return few
    return many


def countWord(n: float, one: str, few: str, many: str) -> str:
    """countWord(3, 'dítě', 'děti', 'dětí') -> '3 děti'"""
    return f"{num(n)} {plural(n, one, few, many)}"


def children(n: float) -> str:
    return countWord(n, "dítě", "děti", "dětí")


def bornSentence(n: float, place: str = "") -> str:
    """bornSentence(3, ' v obci') -> 'se v obci narodily 3 děti' (1 dítě / 3 děti / 5 dětí)"""
    return f"se{place} narodil{plural(n, 'o', 'y', 'o')} {children(n)}"


def changeSentence(subject: str, change: float) -> str:
    """changeSentence('počet obyvatel', -166) -> 'počet obyvatel klesl o 166'"""
    if not change:
        return f"{subject} se nezměnil"
    return f"{subject} {'vzrostl' if change > 0 else 'klesl'} o {num(abs(change))}"
