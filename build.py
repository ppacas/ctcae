"""Build a single self-contained index.html from the extracted JSON + Czech translations."""
import json
from pathlib import Path

ROOT = Path(__file__).parent
TR = json.loads((ROOT / "translations_cs.json").read_text())
PHRASES = TR.get("phrases", {})
TR_FIELDS = ["grade_1", "grade_2", "grade_3", "grade_4", "grade_5", "definition", "navigational_note"]

CHANGE_TOKENS = [
    ("Clarification", "Upřesnění"),
    ("Addition", "Doplnění"),
    ("Deletion", "Odstranění"),
    ("No Change", "Beze změny"),
    ("No change", "Beze změny"),
    ("Primary SOC change", "Změna primárního SOC"),
    ("Navigational Note", "Navigační poznámka"),
    ("Navigational note", "Navigační poznámka"),
    ("Definition", "Definice"),
    ("Grade", "Stupeň"),
    ("Term", "Termín"),
]


def translate_change(en: str) -> str:
    cs = en
    for src, dst in CHANGE_TOKENS:
        cs = cs.replace(src, dst)
    return cs


def annotate(data: list, version: str) -> tuple[int, int]:
    """Add Czech fields to records in-place. Returns (translated, total) field counts."""
    translated = total = 0
    for ae in data:
        ae["version"] = version
        ae["soc_cs"] = TR["soc"].get(ae["soc"], "")
        ae["term_cs"] = TR["terms"].get(ae["meddra_code"], "")
        ae["change_cs"] = translate_change(ae["change"]) if ae["change"] else ""
        for f in TR_FIELDS:
            en = ae[f].strip()
            if not en:
                ae[f + "_cs"] = ""
                continue
            total += 1
            cs = PHRASES.get(en, "")
            ae[f + "_cs"] = cs
            if cs:
                translated += 1
    return translated, total


V5 = json.loads((ROOT / "ctcae_v5.json").read_text())
V6 = json.loads((ROOT / "ctcae_v6.json").read_text()) if (ROOT / "ctcae_v6.json").exists() else []
t5, n5 = annotate(V5, "v5")
t6, n6 = annotate(V6, "v6")
print(f"v5 coverage: {t5}/{n5} = {100*t5//n5 if n5 else 0}%")
if V6:
    print(f"v6 coverage: {t6}/{n6} = {100*t6//n6 if n6 else 0}%")

DATA = V5 + V6
PAYLOAD = json.dumps(DATA, ensure_ascii=False, separators=(",", ":"))

HTML = """<!doctype html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CTCAE — vyhledávač nežádoucích účinků</title>
<style>
  :root {
    --bg: #fafafa;
    --surface: #ffffff;
    --border: #e2e2e2;
    --text: #1a1a1a;
    --muted: #6b6b6b;
    --accent: #8b1a1a;
    --accent-soft: #f8eaea;
    --g1: #e8f4d8;
    --g2: #fcf3c8;
    --g3: #fde0b8;
    --g4: #f8c8c0;
    --g5: #1a1a1a;
    --g5-text: #ffffff;
  }
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; }
  body {
    font: 15px/1.45 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    background: var(--bg);
    color: var(--text);
  }
  header {
    background: var(--accent);
    color: white;
    padding: 18px 22px;
  }
  header h1 { margin: 0; font-size: 20px; font-weight: 600; }
  header .sub { font-size: 13px; opacity: 0.85; margin-top: 4px; }
  .controls {
    position: sticky;
    top: 0;
    z-index: 5;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 12px 22px;
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
  }
  .controls input, .controls select, .controls button {
    font: inherit;
    padding: 8px 12px;
    border: 1px solid var(--border);
    border-radius: 6px;
    background: white;
    color: var(--text);
  }
  .controls input[type=search] { flex: 1 1 280px; min-width: 200px; }
  .controls select { flex: 0 1 320px; }
  .controls .lang { display: inline-flex; border: 1px solid var(--border); border-radius: 6px; overflow: hidden; }
  .controls .lang button {
    border: none;
    border-radius: 0;
    padding: 8px 14px;
    background: white;
    cursor: pointer;
  }
  .controls .lang button.active { background: var(--accent); color: white; }
  .controls .lang button:disabled { opacity: 0.4; cursor: not-allowed; }
  .stats { color: var(--muted); font-size: 13px; margin-left: auto; }
  main { padding: 18px 22px 60px; max-width: 1200px; margin: 0 auto; }
  .soc-group { margin-bottom: 24px; }
  .soc-header {
    font-size: 16px;
    font-weight: 600;
    color: var(--accent);
    padding: 10px 14px;
    background: var(--accent-soft);
    border-radius: 6px;
    margin-bottom: 8px;
  }
  .soc-header .en { color: var(--muted); font-weight: 400; font-size: 13px; margin-left: 8px; }
  details.ae {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 6px;
    margin-bottom: 6px;
  }
  details.ae > summary {
    list-style: none;
    cursor: pointer;
    padding: 10px 14px;
    display: flex;
    align-items: center;
    gap: 12px;
  }
  details.ae > summary::-webkit-details-marker { display: none; }
  details.ae > summary::before {
    content: "▸";
    color: var(--muted);
    transition: transform 0.15s;
    display: inline-block;
    width: 12px;
  }
  details.ae[open] > summary::before { transform: rotate(90deg); }
  .ae-name { flex: 1; font-weight: 500; }
  .ae-name .en { color: var(--muted); font-weight: 400; font-size: 13px; margin-left: 6px; }
  .ae-code { color: var(--muted); font-size: 12px; font-variant-numeric: tabular-nums; }
  .ae-body { padding: 4px 14px 14px 38px; }
  .grades {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 6px;
    margin: 8px 0 14px;
  }
  @media (max-width: 800px) {
    .grades { grid-template-columns: 1fr; }
  }
  .grade {
    border-radius: 6px;
    padding: 8px 10px;
    font-size: 13.5px;
    line-height: 1.4;
    min-height: 60px;
  }
  .grade.empty { opacity: 0.4; font-style: italic; }
  .grade .label { font-weight: 700; font-size: 12px; letter-spacing: 0.5px; display: block; margin-bottom: 4px; }
  .grade-1 { background: var(--g1); }
  .grade-2 { background: var(--g2); }
  .grade-3 { background: var(--g3); }
  .grade-4 { background: var(--g4); }
  .grade-5 { background: var(--g5); color: var(--g5-text); }
  .meta { font-size: 13px; color: var(--text); }
  .meta-row { margin-top: 8px; }
  .meta-label { color: var(--muted); font-weight: 600; margin-right: 6px; }
  .grade .en, .meta .en { color: var(--muted); font-style: italic; font-size: 12px; }
  .grade-5 .en { color: rgba(255,255,255,0.7); }
  mark { background: #fff39e; padding: 0 1px; border-radius: 2px; }
  footer { text-align: center; color: var(--muted); font-size: 12px; padding: 20px; }
  footer a { color: var(--muted); }
  .empty-state { text-align: center; color: var(--muted); padding: 60px 20px; font-style: italic; }
</style>
</head>
<body>
<header>
  <h1>CTCAE — vyhledávač nežádoucích účinků</h1>
  <div class="sub" id="header-sub">Common Terminology Criteria for Adverse Events</div>
</header>
<div class="controls">
  <div class="lang" role="group" aria-label="Verze CTCAE">
    <button id="ver-v5" class="active" type="button">v5.0</button>
    <button id="ver-v6" type="button">v6.0</button>
  </div>
  <input id="q" type="search" placeholder="Hledat (česky, anglicky nebo MedDRA kód)…" autocomplete="off">
  <select id="soc">
    <option value="">Všechny orgánové systémy (SOC)</option>
  </select>
  <div class="lang" role="group" aria-label="Jazyk">
    <button id="lang-cs" class="active" type="button">CZ</button>
    <button id="lang-en" type="button">EN</button>
    <button id="lang-both" type="button">CZ + EN</button>
  </div>
  <span class="stats" id="stats"></span>
</div>
<main id="main"></main>
<footer>
  Data: <a href="https://ctep.cancer.gov/protocoldevelopment/electronic_applications/ctc.htm" target="_blank" rel="noopener">CTCAE v5.0 (NCI)</a>
  · Český překlad: pracovní verze. Anglické originály lze zobrazit přepínačem CZ + EN. Případné nepřesnosti hlaste prosím v repozitáři.
</footer>
<script>
const DATA = __PAYLOAD__;
const HAS_V6 = DATA.some(a => a.version === 'v6');

const SOC_NAME_CS = {};
DATA.forEach(ae => { SOC_NAME_CS[ae.soc] = ae.soc_cs; });

const $q = document.getElementById('q');
const $soc = document.getElementById('soc');
const $main = document.getElementById('main');
const $stats = document.getElementById('stats');
const $headerSub = document.getElementById('header-sub');
const $langs = { cs: document.getElementById('lang-cs'), en: document.getElementById('lang-en'), both: document.getElementById('lang-both') };
const $vers = { v5: document.getElementById('ver-v5'), v6: document.getElementById('ver-v6') };

let lang = 'cs';
let version = 'v5';
if (!HAS_V6 && $vers.v6) $vers.v6.disabled = true;

const VERSION_INFO = {
  v5: 'Common Terminology Criteria for Adverse Events, verze 5.0 (NCI/NIH, listopad 2017)',
  v6: 'Common Terminology Criteria for Adverse Events, verze 6.0 (NCI/NIH, leden 2026)',
};

function rebuildSocOptions() {
  $soc.innerHTML = '<option value="">Všechny orgánové systémy (SOC)</option>';
  const socList = [...new Set(DATA.filter(a => a.version === version).map(a => a.soc))]
    .sort((a, b) => (SOC_NAME_CS[a] || a).localeCompare(SOC_NAME_CS[b] || b, 'cs'));
  socList.forEach(soc => {
    const opt = document.createElement('option');
    opt.value = soc;
    opt.textContent = SOC_NAME_CS[soc] || soc;
    $soc.appendChild(opt);
  });
}
rebuildSocOptions();
$headerSub.textContent = VERSION_INFO[version];

function escapeHtml(s) {
  return (s || '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
function highlight(text, query) {
  if (!query) return escapeHtml(text);
  const escaped = escapeHtml(text);
  const re = new RegExp('(' + query.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&') + ')', 'gi');
  return escaped.replace(re, '<mark>$1</mark>');
}
function norm(s) { return (s || '').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, ''); }

// Picks the text to show for a paired EN/CS field according to the active language.
// Returns {text, html}: text is plain (used for emptiness check), html is escaped + ready to insert.
function pickText(en, cs) {
  en = en || '';
  cs = cs || '';
  if (lang === 'en') return { text: en, html: escapeHtml(en) };
  if (lang === 'cs') {
    const t = cs || en;
    return { text: t, html: escapeHtml(t) };
  }
  // both
  if (!en && !cs) return { text: '', html: '' };
  if (cs && cs !== en) return { text: cs || en, html: escapeHtml(cs) + ' <span class="en">' + escapeHtml(en) + '</span>' };
  return { text: en, html: escapeHtml(en) };
}

function termDisplay(ae) {
  const cs = ae.term_cs || ae.term;
  if (lang === 'cs') return escapeHtml(cs);
  if (lang === 'en') return escapeHtml(ae.term);
  return escapeHtml(cs) + (ae.term_cs && ae.term_cs !== ae.term ? '<span class="en">' + escapeHtml(ae.term) + '</span>' : '');
}
function socDisplay(soc) {
  const cs = SOC_NAME_CS[soc] || soc;
  if (lang === 'cs') return escapeHtml(cs);
  if (lang === 'en') return escapeHtml(soc);
  return escapeHtml(cs) + '<span class="en">' + escapeHtml(soc) + '</span>';
}

function render() {
  const queryRaw = $q.value.trim();
  const query = norm(queryRaw);
  const socFilter = $soc.value;

  let filtered = DATA.filter(a => a.version === version);
  const totalForVersion = filtered.length;
  if (socFilter) filtered = filtered.filter(a => a.soc === socFilter);
  if (query) {
    filtered = filtered.filter(a =>
      norm(a.term).includes(query) ||
      norm(a.term_cs).includes(query) ||
      norm(a.soc).includes(query) ||
      norm(a.soc_cs).includes(query) ||
      norm(a.definition).includes(query) ||
      norm(a.definition_cs).includes(query) ||
      a.meddra_code.includes(query)
    );
  }

  $stats.textContent = filtered.length === totalForVersion
    ? filtered.length + ' nežádoucích účinků'
    : filtered.length + ' z ' + totalForVersion + ' nežádoucích účinků';

  if (filtered.length === 0) {
    $main.innerHTML = '<div class="empty-state">Žádný nežádoucí účinek neodpovídá zadanému filtru.</div>';
    return;
  }

  // Group by SOC, preserving Czech alphabetical order
  const groups = new Map();
  filtered.forEach(ae => {
    if (!groups.has(ae.soc)) groups.set(ae.soc, []);
    groups.get(ae.soc).push(ae);
  });
  const orderedSocs = [...groups.keys()].sort((a, b) =>
    (SOC_NAME_CS[a] || a).localeCompare(SOC_NAME_CS[b] || b, 'cs')
  );

  const html = orderedSocs.map(soc => {
    const items = groups.get(soc).slice().sort((a, b) =>
      (a.term_cs || a.term).localeCompare(b.term_cs || b.term, 'cs')
    );
    const rows = items.map(ae => renderAE(ae, queryRaw)).join('');
    return '<section class="soc-group">'
      + '<div class="soc-header">' + socDisplay(soc) + '</div>'
      + rows
      + '</section>';
  }).join('');

  $main.innerHTML = html;
}

function renderAE(ae, queryRaw) {
  const nameHtml = lang === 'cs'
    ? highlight(ae.term_cs || ae.term, queryRaw)
    : lang === 'en'
      ? highlight(ae.term, queryRaw)
      : highlight(ae.term_cs || ae.term, queryRaw)
        + (ae.term_cs && ae.term_cs !== ae.term ? '<span class="en">' + highlight(ae.term, queryRaw) + '</span>' : '');

  const grades = [1,2,3,4,5].map(n => {
    const en = ae['grade_' + n];
    const cs = ae['grade_' + n + '_cs'];
    const display = pickText(en, cs);
    if (!display.text) return '<div class="grade grade-' + n + ' empty"><span class="label">Stupeň ' + n + '</span>—</div>';
    return '<div class="grade grade-' + n + '"><span class="label">Stupeň ' + n + '</span>' + display.html + '</div>';
  }).join('');

  let meta = '';
  const def = pickText(ae.definition, ae.definition_cs);
  if (def.text) meta += '<div class="meta-row"><span class="meta-label">Definice:</span>' + def.html + '</div>';
  const nav = pickText(ae.navigational_note, ae.navigational_note_cs);
  if (nav.text) meta += '<div class="meta-row"><span class="meta-label">Navigační poznámka:</span>' + nav.html + '</div>';
  const chg = pickText(ae.change, ae.change_cs);
  if (chg.text) meta += '<div class="meta-row"><span class="meta-label">Změna v této verzi:</span>' + chg.html + '</div>';

  return '<details class="ae">'
    + '<summary>'
    +   '<span class="ae-name">' + nameHtml + '</span>'
    +   '<span class="ae-code">' + ae.meddra_code + '</span>'
    + '</summary>'
    + '<div class="ae-body">'
    +   '<div class="grades">' + grades + '</div>'
    +   '<div class="meta">' + meta + '</div>'
    + '</div>'
    + '</details>';
}

$q.addEventListener('input', render);
$soc.addEventListener('change', render);
Object.entries($langs).forEach(([key, btn]) => {
  btn.addEventListener('click', () => {
    lang = key;
    Object.values($langs).forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    render();
  });
});
Object.entries($vers).forEach(([key, btn]) => {
  if (!btn) return;
  btn.addEventListener('click', () => {
    if (btn.disabled) return;
    version = key;
    Object.values($vers).forEach(b => b && b.classList.remove('active'));
    btn.classList.add('active');
    $headerSub.textContent = VERSION_INFO[version];
    rebuildSocOptions();
    render();
  });
});

render();
</script>
</body>
</html>
"""

OUT = ROOT / "index.html"
OUT.write_text(HTML.replace("__PAYLOAD__", PAYLOAD))
print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes, {len(DATA)} AEs)")
