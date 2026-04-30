"""Extract CTCAE v6.0 from the official Clean Copy xlsx sheet to JSON."""
import json
from pathlib import Path

import openpyxl

ROOT = Path(__file__).parent
XLSX = ROOT / "CTCAE v6.0 Final Clean-Tracked-Mapping_w_OS_Jan2026.xlsx"
JSON_OUT = ROOT / "ctcae_v6.json"
SHEET = "CTCAE v6.0 Clean Copy"


def clean(s):
    if s is None:
        return ""
    s = str(s).strip()
    if s == "-":
        return ""
    return s


def main() -> None:
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    ws = wb[SHEET]

    rows = ws.iter_rows(values_only=True)
    raw_header = next(rows)
    header = [str(h).replace("\xa0", " ").strip() if h else "" for h in raw_header]
    idx = {name: i for i, name in enumerate(header)}

    def col(name):
        return idx[name]

    aes = []
    for row in rows:
        if not any(row):
            continue
        code = clean(row[col("CTCAE v6.0 MedDRA 28.0 LLT Code")])
        if not code:
            continue
        aes.append({
            "meddra_code": code,
            "soc": clean(row[col("CTCAE v6.0 MedDRA 28.0 SOC")]),
            "term": clean(row[col("CTCAE v6.0 MedDRA 28.0 Term")]),
            "grade_1": clean(row[col("Grade 1")]),
            "grade_2": clean(row[col("Grade 2")]),
            "grade_3": clean(row[col("Grade 3")]),
            "grade_4": clean(row[col("Grade 4")]),
            "grade_5": clean(row[col("Grade 5")]),
            "definition": clean(row[col("Definition")]),
            "navigational_note": clean(row[col("Navigational Note")]),
            "change": clean(row[col("CTCAE v6.0 Change")]),
        })

    socs = {}
    for ae in aes:
        socs[ae["soc"]] = socs.get(ae["soc"], 0) + 1

    print(f"Extracted {len(aes)} adverse events across {len(socs)} SOCs")
    for soc, n in sorted(socs.items()):
        print(f"  {n:4d}  {soc}")

    JSON_OUT.write_text(json.dumps(aes, ensure_ascii=False, indent=2))
    print(f"Wrote {JSON_OUT}")


if __name__ == "__main__":
    main()
