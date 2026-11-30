"""
Export dat pro statický web (GitHub Pages): pro každou obec uloží odpověď API jako JSON
a seznam obcí pro vyhledávání. Spouští se po data_updater.py.

Výstup: frontend/public/data/municipalities.json a frontend/public/data/obec/{kod}.json
"""
import json
from pathlib import Path

from main import getMunicipality, municipalities

OUT_DIR = Path(__file__).parent.parent / "frontend" / "public" / "data"


def writeJson(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"), default=float), encoding="utf-8")


def export(outDir: Path = OUT_DIR) -> int:
    (outDir / "obec").mkdir(parents=True, exist_ok=True)
    df = municipalities()
    writeJson(outDir / "municipalities.json", df[["code", "name", "district", "key"]].to_dict("records"))
    for code in df.code:
        writeJson(outDir / "obec" / f"{code}.json", getMunicipality(code))
    return len(df)


if __name__ == "__main__":
    print(f"Exportováno {export()} obcí do {OUT_DIR}")
