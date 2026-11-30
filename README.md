# Demografický průvodce starosty

Web, na kterém starosta vyhledá svou obec a uvidí několik vybraných demografických ukazatelů, jejich srovnání
s krajem a ČR, krátký výklad a doporučení s odkazem na odborný zdroj. Praktický výstup semestrální práce
(fáze 2), vychází z rešerše (fáze 1).

## Spuštění

```bash
# 1) data + backend
cd backend
pip install -r requirements.txt
python data_updater.py          # stáhne data ČSÚ (~700 MB do data/raw) a vytvoří data/demography.db; poprvé ~5 min
uvicorn main:app --reload       # API na http://localhost:8000 (dokumentace /docs)

# 2) frontend (druhý terminál)
cd frontend
npm install
npm run dev                     # http://localhost:5173 (volání /api přesměruje na backend)
```

Testy: `cd backend && pytest`

## Data (vše ČSÚ, za obce, aktuální číselník obcí)

| Data | Zdroj | Roky |
|---|---|---|
| Počet obyvatel, narození, přistěhovalí, vystěhovalí, věk 0–14 a 65+, dokončené byty | [Databáze MOS – otevřená data](https://csu.gov.cz/produkty/databaze-mos-otevrena-data) | 2015–2025 (byty do 2024) |
| Věk po 5letých skupinách a pohlaví (pyramida, podíl 80+) | [Sčítání 2021 – otevřená data](https://csu.gov.cz/produkty/vysledky-scitani-2021-otevrena-data), `sldb2021_vek5_pohlavi` | 2021 |
| Děti 3–5 a 6–14 let | tamtéž, `sldb2021_vek1_pohlavi` (jen obce s 1 000+ obyvateli) | 2021 |
| Příslušnost obcí ke krajům | DataStat, sada RSO05 | 2025 |

Kraj a ČR se počítají součtem obcí ze stejných dat a roku (u Sčítání se berou řádky za kraj a ČR).
ČSÚ za obce každoročně nezveřejňuje věk po jednotlivých letech ani skupinu 80+, proto jsou tyto údaje ze Sčítání 2021.

## Struktura

| Soubor | Účel |
|---|---|
| `backend/data_updater.py` | stažení a zpracování dat → SQLite (`territory`, `yearly_stat`, `census_age`) |
| `backend/indicators.py` | výpočet ukazatelů (stejně pro obec, kraj i ČR) a karty pro web |
| `backend/expertRules.py` | 4 pravidla s podmínkami vůči kraji / směru vývoje a citacemi |
| `backend/main.py` | API: `GET /api/municipalities?q=`, `GET /api/municipality/{kod_obce}` |
| `frontend/src/components/` | vyhledávání, rady, karty ukazatelů, vývoj v čase, pyramida, stránka Zdroje |

## Rozšiřování

- **Nové pravidlo:** funkce `(obec, kraj) -> advice | None` v `expertRules.py`, přidat do `RULES`.
- **Nový ukazatel:** výpočet v `computeIndicators`, karta v `buildCards`; nová data MOS = kód v `MOS_INDICATORS`.
