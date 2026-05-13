# ============================================================
# Einfache Verkehrs-Datenanalyse (Basis Lkw-Verkehrsportal)
# – prüft 3 Hypothesen ohne Programmierwissen –
#
# Benötigt: .csv/.tsv-Datei (Toll-Collect CSV-Datei) im gleichen Ordner
# Ausgaben: Klartext-Fazit + 2 Diagramme (PNG) + Mini-Qualitätscheck
# ============================================================

import pandas as pd, numpy as np, ast, csv, re

from pathlib import Path
import matplotlib.pyplot as plt

# ------------------------------------------------------------
# DATENDATEI FEST DEFINIEREN (Setting)
# ------------------------------------------------------------
print("🔎 Suche nach Daten…")

# Ordner, in dem dieses Skript liegt (z.B. C:\\_FHM_Lecture\\BIS_Code\\Lkw-Verkehrsanalyse)
data_dir = Path(__file__).parent

# Basisname deiner Datei ohne Endung
base_name = "abschnitte_2025-03_rev"

# Versuche, die Datei mit .csv, .tsv oder .txt zu finden
data_path = None
for ext in [".csv", ".tsv", ".txt"]:
    candidate = data_dir / f"{base_name}{ext}"
    if candidate.exists():
        data_path = candidate
        break

if data_path is None:
    raise SystemExit(
        "Keine passende Datendatei gefunden.\n"
        "Bitte stelle sicher, dass im gleichen Ordner wie dieses Skript eine Datei mit einem der Namen liegt:\n"
        f'- {base_name}.csv\n'
        f'- {base_name}.tsv\n'
        f'- {base_name}.txt\n'
    )

print(f"Gefundene Datei: {data_path.name}")

# --- Trennzeichen robust erkennen (Fallback auf ; , \t) ---
sample = data_path.read_text(errors="ignore")[:20000]
try:
    sep = csv.Sniffer().sniff(sample).delimiter
except Exception:
    sep = "\t" if "\t" in sample else (";" if ";" in sample else ",")

print(f"Erkanntes Trennzeichen: {repr(sep)}")

# --- Laden: zunächst alles als String, dann gezielt umwandeln ---
df = pd.read_csv(data_path, sep=sep, dtype=str)
df.columns = [c.strip().lower() for c in df.columns]
df = df.applymap(lambda x: x.strip() if isinstance(x, str) else x)

# --- Hilfsfunktion: "sicher" in Zahl umwandeln (Kommas, Fremdzeichen entfernen) ---
def to_num(series):
    if series.dtype != object:
        return pd.to_numeric(series, errors="coerce")
    s = series.str.replace(",", ".", regex=False)
    # Nur Ziffern, Punkt, Minus behalten:
    s = s.str.replace(r"[^0-9\.\-]", "", regex=True)
    return pd.to_numeric(s, errors="coerce")

# --- Datum parsen (falls vorhanden) ---
if "datum" in df.columns:
    df["datum"] = pd.to_datetime(df["datum"], errors="coerce", dayfirst=True)

# --- 'daten' (Dict) herauslösen und wesentliche Mittelwerte extrahieren ---
for key in ["daten"]:
    if key not in df.columns:
        df[key] = None

def parse_meta(x):
    try:
        return ast.literal_eval(x) if isinstance(x, str) else {}
    except Exception:
        return {}

meta = df["daten"].apply(parse_meta)

keys_1m = [
    "anzahl_befahrungen_mittelw_1m",
    "anzahl_einfahrten_mittelw_1m",
    "anzahl_ausfahrten_mittelw_1m",
]
for k in keys_1m:
    df[k] = meta.apply(lambda d: d.get(k, np.nan))

# --- numerische Kernspalten konvertieren ---
num_candidates = [
    "anzahl_befahrungen", "anzahl_einfahrten", "anzahl_ausfahrten",
    "laenge_km", "fahrleistung_km"
] + keys_1m

for c in num_candidates:
    if c in df.columns:
        df[c] = to_num(df[c])

print("\n📋 Kurzprofil:")
print(f"Zeilen: {len(df)}, Spalten: {df.shape[1]}")
print(
    "Wichtigste Spalten vorhanden?",
    {c: (c in df.columns) for c in [
        "anzahl_einfahrten_mittelw_1m",
        "anzahl_befahrungen_mittelw_1m",
        "fahrleistung_km",
    ]},
)

# ============================================================
# HYPOTHESEN-PRÜFUNG (sehr einfach gehalten)
# H1: Mehr Einfahrten (1M) -> mehr Fahrleistung
# H2: Mehr Befahrungen (1M) -> mehr Fahrleistung
# H3: Datenqualität: Auffälligkeiten/NaN/Negativwerte
# ============================================================

def corr_simple(x, y):
    x = pd.to_numeric(x, errors="coerce")
    y = pd.to_numeric(y, errors="coerce")
    mask = x.notna() & y.notna()
    if mask.sum() < 3:
        return np.nan, int(mask.sum())
    return x[mask].corr(y[mask]), int(mask.sum())

findings = []

# H1
if {"anzahl_einfahrten_mittelw_1m", "fahrleistung_km"}.issubset(df.columns):
    r, n = corr_simple(df["anzahl_einfahrten_mittelw_1m"], df["fahrleistung_km"])
    findings.append(("H1", r, n, "Einfahrten (1M) ↔ Fahrleistung (km)"))

# H2
if {"anzahl_befahrungen_mittelw_1m", "fahrleistung_km"}.issubset(df.columns):
    r2, n2 = corr_simple(df["anzahl_befahrungen_mittelw_1m"], df["fahrleistung_km"])
    findings.append(("H2", r2, n2, "Befahrungen (1M) ↔ Fahrleistung (km)"))

# H3 – einfache Qualitätschecks
issues = []
for c in ["anzahl_befahrungen", "anzahl_einfahrten", "anzahl_ausfahrten", "laenge_km", "fahrleistung_km"]:
    if c in df.columns:
        if (df[c] < 0).sum() > 0:
            issues.append(f"Negative Werte in {c}: {(df[c] < 0).sum()} Zeilen")
        if df[c].isna().mean() > 0.2:
            issues.append(f"Viele fehlende/unklare Werte in {c}: {df[c].isna().mean():.0%}")
if {"anzahl_befahrungen", "laenge_km", "fahrleistung_km"}.issubset(df.columns):
    approx = df["anzahl_befahrungen"] * df["laenge_km"]
    ratio = (df["fahrleistung_km"] / approx.replace(0, np.nan))
    if ratio.notna().sum() >= 5:
        p05, p50, p95 = ratio.quantile([.05, .5, .95]).tolist()
        issues.append(
            f"Plausibilität (fahrleistung ≈ bef.*länge), "
            f"Ratio p50={p50:.2f} (p05={p05:.2f}, p95={p95:.2f})"
        )

# --- Ergebnisse in Alltagssprache ausgeben ---
def strength(r):
    if pd.isna(r):
        return "keine Aussage (zu wenig Daten)"
    a = abs(r)
    if a < 0.1:
        return f"sehr schwach (r={r:.2f})"
    if a < 0.3:
        return f"schwach (r={r:.2f})"
    if a < 0.5:
        return f"moderat (r={r:.2f})"
    return f"stark (r={r:.2f})"

print("\n✅ HYPOTHESEN – Kurzfazit")
for name, r, n, label in findings:
    richtung = "positiv" if (pd.notna(r) and r > 0) else ("negativ" if pd.notna(r) else "unbekannt")
    print(f"- {name}: {label} | Beobachtungen n={n} | Richtung: {richtung} | Stärke: {strength(r)}")

print("\n🧪 Datenqualität – Hinweise")
print("- " + "\n- ".join(issues) if issues else "Keine auffälligen Probleme gefunden.")

# ============================================================
# SIMPLE DIAGRAMME (PNG-Dateien)
# ============================================================
def scatter_plot(xcol, ycol, xlab, ylab, fname):
    if xcol not in df.columns or ycol not in df.columns:
        return
    x = pd.to_numeric(df[xcol], errors="coerce")
    y = pd.to_numeric(df[ycol], errors="coerce")
    mask = x.notna() & y.notna()
    if mask.sum() < 3:
        return
    plt.figure()
    plt.scatter(x[mask], y[mask], alpha=0.6)
    # einfacher Linien-Fit
    m, b = np.polyfit(x[mask], y[mask], 1)
    xs = np.linspace(x[mask].min(), x[mask].max(), 100)
    plt.plot(xs, m * xs + b)
    plt.xlabel(xlab)
    plt.ylabel(ylab)
    plt.title(f"{xlab} vs. {ylab} (n={mask.sum()})")
    plt.tight_layout()
    plt.savefig(fname, dpi=120)
    plt.close()
    print(f"🖼️ Diagramm gespeichert: {fname}")

scatter_plot(
    "anzahl_einfahrten_mittelw_1m",
    "fahrleistung_km",
    "Einfahrten (1M)",
    "Fahrleistung (km)",
    "plot_einfahrten_vs_fahrleistung.png",
)
scatter_plot(
    "anzahl_befahrungen_mittelw_1m",
    "fahrleistung_km",
    "Befahrungen (1M)",
    "Fahrleistung (km)",
    "plot_befahrungen_vs_fahrleistung.png",
)
print("\n📊 Ergebnis des Hypothesentest")

# Standardwerte: falls etwas nicht berechnet werden konnte
status = {"H1": "keine Aussage", "H2": "keine Aussage", "H3": "keine Aussage"}

# H1 und H2 anhand der berechneten Korrelationen aus 'findings' bewerten
for name, r, n, label in findings:
    if pd.isna(r) or n < 3:
        status[name] = "keine Aussage"  # zu wenig Daten
    else:
        # Erwartung: positiver Zusammenhang. Sehr schwach (|r| < 0.1) => "nein"
        if r <= 0 or abs(r) < 0.1:
            status[name] = "nein"
        else:
            status[name] = "ja"

# H3: Datenqualität gilt als "ja", wenn keine Issues gefunden wurden
status["H3"] = "ja" if not issues else "nein"

print(f"H1: {status['H1']}")
print(f"H2: {status['H2']}")
print(f"H3: {status['H3']}")

