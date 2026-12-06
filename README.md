# Demografický průvodce starosty

Web, na kterém starosta vyhledá svou obec a uvidí několik vybraných demografických ukazatelů, jejich srovnání
s krajem a ČR, krátký výklad a doporučení s odkazem na odborný zdroj. Praktický výstup semestrální práce
(fáze 2), vychází z rešerše (fáze 1).

Web: **https://prcv00.github.io/demograficky-pruvodce/**

## Spuštění

```bash
# 1) data (jednou ročně, po vydání nových dat ČSÚ)
cd backend
pip install -r requirements.txt
python data_updater.py          # stáhne data ČSÚ (~700 MB do data/raw) a vytvoří data/demography.db; ~5 min
python export_static.py         # předpočítá JSON pro web do frontend/public/data (~50 MB); ~3 min

# 2) web
cd ../frontend
npm install
npm run dev                     # http://localhost:5173/demograficky-pruvodce/
```

Web nepotřebuje server: frontend čte předpočítané JSON soubory, proto běží i na GitHub Pages.
Backend (FastAPI) slouží k výpočtům a pro vývoj: `uvicorn main:app --reload` (dokumentace API na /docs).

Testy: `cd backend && pytest`

## Nasazení na GitHub Pages

Po exportu dat sestavte web a nahrajte složku `dist` do větve `gh-pages`:

```bash
cd frontend && npm run build
git -C dist init -q -b gh-pages && git -C dist add -A && git -C dist commit -qm "Nasazení"
git -C dist push -f https://github.com/prcv00/demograficky-pruvodce gh-pages
```

V nastavení repozitáře (Settings → Pages) musí být zdroj „Deploy from a branch“, větev `gh-pages`, složka `/ (root)`.

## Data (vše ČSÚ, za obce, aktuální číselník obcí)

| Data | Zdroj | Roky |
|---|---|---|
| Počet obyvatel, narození, přistěhovalí, vystěhovalí, věk 0–14 a 65+, dokončené byty, mateřské školy a děti v nich | [Databáze MOS – otevřená data](https://csu.gov.cz/produkty/databaze-mos-otevrena-data) | 2015–2025 (byty do 2024) |
| Věk po 5letých skupinách a pohlaví (pyramida, podíl 80+) | [Sčítání 2021 – otevřená data](https://csu.gov.cz/produkty/vysledky-scitani-2021-otevrena-data), `sldb2021_vek5_pohlavi` | 2021 |
| Děti 3–5 a 6–14 let | tamtéž, `sldb2021_vek1_pohlavi` (jen obce s 1 000+ obyvateli) | 2021 |
| Příslušnost obcí ke krajům | DataStat, sada RSO05 | 2025 |

Kraj a ČR se počítají součtem obcí ze stejných dat a roku (u Sčítání se berou řádky za kraj a ČR).
ČSÚ za obce každoročně nezveřejňuje věk po jednotlivých letech ani skupinu 80+, proto jsou tyto údaje ze Sčítání 2021.

**Zlom v řadě počtu obyvatel v roce 2021.** Podle [metodiky ČSÚ](https://csu.gov.cz/pocet_obyvatel_m) je bilance
obyvatel od roku 2021 založena na výsledcích Sčítání 2021 (roky 2011–2020 na Sčítání 2011) a ČSÚ starší údaje zpětně
nereviduje. Řada MOS před rokem 2021 proto není s pozdějšími roky plně srovnatelná (u obcí, krajů i ČR; za ČR činí
skok zhruba −200 tisíc obyvatel). Web změnu za 10 let ponechává, ale u ukazatele i u změny počtu dětí 2019–2025 uvádí
poznámku a v grafu počtu obyvatel vyznačuje zlom v roce 2021.

## Struktura

| Soubor | Účel |
|---|---|
| `backend/data_updater.py` | stažení a zpracování dat → SQLite (`territory`, `yearly_stat`, `census_age`) |
| `backend/indicators.py` | výpočet ukazatelů (stejně pro obec, kraj i ČR), přehled „Obec v jednom pohledu“ a karty pro web |
| `backend/expertRules.py` | 10 pravidel s podmínkami vůči kraji / směru vývoje a citacemi |
| `backend/main.py` | API: `GET /api/municipalities?q=`, `GET /api/municipality/{kod_obce}` |
| `backend/export_static.py` | export odpovědí API do JSON pro statický web |
| `frontend/src/components/` | záhlaví a pozadí se siluetou obce, vyhledávání, přehled obce, rady, karty ukazatelů, 4 kroky pro každou obec, vývoj v čase, pyramida, stránka Zdroje; karta obce k tisku na A4 (Ant Design + Recharts) |
| `frontend/src/theme.js` | vzhled na jednom místě: téma Ant Design (ostré hrany), přepínač světlý / tmavý režim, barvy témat, styl grafů |

## Možnosti rozšíření

Návrhy navazují na rešeršní studii (kapitola nebo zdroj v závorce).

**Data a kontext**

1. **Krajské projekce ČSÚ jako kontext** – např. úbytek obyvatel kraje do roku 2080. Jde o projekci za kraj, ne předpověď pro obec (kap. 1.1; ČSÚ, 2024).
2. **Projekce MŠMT za ORP** – počet dětí v mateřských školách do roku 2035 přímo vedle dat obce, dnes jen odkazem (kap. 1.4; Jelen, 2025).
3. **Kapacity škol** – skutečná kapacita školky a školy proti počtu dětí, podle doporučení zpřesnit kapacity (kap. 3.1; Šrámková, 2026, s. 6).
4. **Přesnější ukazatel SDG 11.3.1** – růst zastavěné plochy místo dokončených bytů (kap. 1.5; UN-Habitat, 2025).

**Funkce pro starosty**

5. **Pohled na okolní obce a ORP** – mapa a souhrn sousedních obcí jako podklad pro spolupráci; spolehlivější i pro malé obce (kap. 3.1; Šrámková, 2026, s. 6; Gargulák, 2025, snímek 16).
6. **Scénář „co když postavíme X bytů“** – po vzoru Populačního kalkulátoru pro celou ČR, výslovně jako orientační scénář, ne předpověď (kap. 1.4; Jirásek, 2025, s. 15).
7. **Slučování ředitelství škol pod 180 dětí do roku 2028** – upozornění pro obce, kterých se týká (kap. 2.1; Gargulák, 2025, snímek 9).
8. **Kontrolní seznam WHO** pro věkově přátelskou obec v osmi oblastech (kap. 1.5; World Health Organization, 2007).

**Provoz a ověření**

9. **Automatická roční aktualizace** po vydání nových dat ČSÚ – `data_updater.py` a `export_static.py` spouštěné pravidelně (např. GitHub Actions).
10. **Ověření se starosty** – test srozumitelnosti rad a toho, co chybí, se skutečnými starosty (např. přes Svaz měst a obcí ČR).

## Rozšiřování

- **Nové pravidlo:** funkce `(obec, kraj, cr) -> advice | None` v `expertRules.py`, přidat do `RULES`.
- **Nový ukazatel:** výpočet v `computeIndicators`, karta v `buildCards`; nová data MOS = kód v `MOS_INDICATORS`.
