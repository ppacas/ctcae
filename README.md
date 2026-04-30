# CTCAE — český vyhledávač nežádoucích účinků

Jednoduchý jednoúborový HTML nástroj pro rychlé vyhledávání nežádoucích účinků dle klasifikace CTCAE (Common Terminology Criteria for Adverse Events) v češtině. Obsahuje verze **v5.0** (NCI/NIH, listopad 2017) a **v6.0** (NCI/NIH, leden 2026), mezi kterými lze přepínat.

## Použití

Otevřete [`index.html`](index.html) v jakémkoli prohlížeči. Žádný server ani instalace.

Nasazení na GitHub Pages: zapnout v *Settings → Pages → Deploy from branch → main*; index.html je v kořeni.

## Funkce

- v5.0: 837 nežádoucích účinků ve 26 orgánových systémech (SOC)
- v6.0: 850 nežádoucích účinků ve 26 SOC (60 nových AE oproti v5)
- Plně přeloženo do češtiny: SOC, název AE, stupně 1–5, definice, navigační poznámky, popis změny ve verzi
- Vyhledávání (česky / anglicky / MedDRA kód) s diakritikou nebo bez
- Filtrování podle SOC
- Přepínač zobrazení: CZ / EN / CZ + EN
- Přepínač verze: v5.0 / v6.0

## Obsah repozitáře

| Soubor | Účel |
| --- | --- |
| `index.html` | Hotová aplikace s vloženými daty obou verzí (jediné, co uživatelé potřebují) |
| `ctcae_v5.json` | Strukturovaná data v5.0 extrahovaná z oficiálního CSV |
| `ctcae_v6.json` | Strukturovaná data v6.0 extrahovaná z oficiálního xlsx |
| `translations_cs.json` | Slovník frází (sdílený mezi verzemi) + české názvy SOC a AE |
| `extract_v5.py` | CSV → `ctcae_v5.json` |
| `extract_v6.py` | xlsx → `ctcae_v6.json` |
| `build.py` | JSON + překlady → `index.html` |
| `CTCAE_v5.0.csv` | Oficiální zdrojová data NCI (v5) |

Po editaci `translations_cs.json` přebuďte HTML:

```bash
python3 build.py
```

## Zdroj dat

[NCI CTCAE](https://ctep.cancer.gov/protocoldevelopment/electronic_applications/ctc.htm) — v5.0 publikováno 27. listopadu 2017, v6.0 leden 2026.

## Upozornění

Český překlad je pracovní verze. Anglické originály lze v aplikaci kdykoli zobrazit. Při zjištění nepřesnosti otevřete prosím issue.

## Licence

Strukturovaná data CTCAE pocházejí z NCI a nepodléhají autorským omezením; český překlad a kód: MIT.
