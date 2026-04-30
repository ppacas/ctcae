# CTCAE v5.0 — český vyhledávač nežádoucích účinků

Jednoduchý jednoúborový HTML nástroj pro rychlé vyhledávání nežádoucích účinků dle klasifikace CTCAE v5.0 (Common Terminology Criteria for Adverse Events) v češtině.

## Použití

Otevřete [`index.html`](index.html) v jakémkoli prohlížeči. Žádný server ani instalace.

Nasazení na GitHub Pages: zapnout v *Settings → Pages → Deploy from branch → main*; index.html je v kořeni.

## Funkce

- 837 nežádoucích účinků ve 26 orgánových systémech (SOC)
- Plně přeloženo do češtiny: SOC, název AE, stupně 1–5, definice, navigační poznámky
- Vyhledávání (česky / anglicky / MedDRA kód) s diakritikou nebo bez
- Filtrování podle SOC
- Přepínač zobrazení: CZ / EN / CZ + EN

## Obsah repozitáře

| Soubor | Účel |
| --- | --- |
| `index.html` | Hotová aplikace s vloženými daty (jediné, co uživatelé potřebují) |
| `ctcae_v5.json` | Strukturovaná data extrahovaná z oficiálního CSV |
| `translations_cs.json` | Slovník frází + per-AE české překlady |
| `extract_v5.py` | CSV → JSON |
| `build.py` | JSON + překlady → `index.html` |
| `CTCAE_v5.0.csv` | Oficiální zdrojová data NCI |

Po editaci `translations_cs.json` přebuďte HTML:

```bash
python3 build.py
```

## Zdroj dat

[NCI CTCAE v5.0](https://ctep.cancer.gov/protocoldevelopment/electronic_applications/ctc.htm), publikováno 27. listopadu 2017.

## Upozornění

Český překlad je pracovní verze. Anglické originály lze v aplikaci kdykoli zobrazit. Při zjištění nepřesnosti otevřete prosím issue.

## Licence

Strukturovaná data CTCAE pocházejí z NCI a nepodléhají autorským omezením; český překlad a kód: MIT.
