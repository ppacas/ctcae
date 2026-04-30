"""Convert the official CTCAE v5.0 CSV to JSON."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).parent
CSV_IN = ROOT / "CTCAE_v5.0.csv"
JSON_OUT = ROOT / "ctcae_v5.json"


def clean(s: str) -> str:
    s = (s or "").strip()
    # CSV uses " -" for "no grade defined" — normalise to empty string
    if s == "-" or s == "- ":
        return ""
    return s


def main() -> None:
    aes = []
    with CSV_IN.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        # Header has non-breaking spaces ("Grade 1 \xa0\xa0") — normalise on lookup.
        norm = {k.replace("\xa0", " ").strip(): k for k in reader.fieldnames}
        def col(name: str) -> str:
            return norm[name]
        for row in reader:
            aes.append({
                "meddra_code": clean(row[col("MedDRA Code")]),
                "soc": clean(row[col("MedDRA SOC")]),
                "term": clean(row[col("CTCAE Term")]),
                "grade_1": clean(row[col("Grade 1")]),
                "grade_2": clean(row[col("Grade 2")]),
                "grade_3": clean(row[col("Grade 3")]),
                "grade_4": clean(row[col("Grade 4")]),
                "grade_5": clean(row[col("Grade 5")]),
                "definition": clean(row[col("Definition")]),
                "navigational_note": clean(row[col("Navigational Note")]),
                "change": clean(row[col("CTCAE v5.0 Change")]),
            })

    socs: dict[str, int] = {}
    for ae in aes:
        socs[ae["soc"]] = socs.get(ae["soc"], 0) + 1

    print(f"Extracted {len(aes)} adverse events across {len(socs)} SOCs")
    for soc, n in sorted(socs.items()):
        print(f"  {n:4d}  {soc}")

    JSON_OUT.write_text(json.dumps(aes, ensure_ascii=False, indent=2))
    print(f"Wrote {JSON_OUT}")


if __name__ == "__main__":
    main()
