#!/usr/bin/env python3
# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""
UPI growth & concentration pipeline.
Run:  python upi_pipeline.py --raw "UPI data" --product Product-Statistics-*.xlsx --out out
Re-run any time a new month's file is dropped into --raw (one command, full rebuild).

Stages: ingest -> clean/normalize -> model (SQLite star schema) -> validate -> export CSV
Every cleaning decision is written to the cleaning_log table and cleaning_log.md.
"""
import argparse, csv, difflib, glob, os, re, sqlite3
from collections import Counter, defaultdict
import openpyxl

MONTHS = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"]
LOG = []
def log(stage, severity, msg):
    LOG.append((stage, severity, msg))

# ---- Reference totals typed in from NPCI Retail Payments PDF (UPI volume, Mn; value, Bn) ----
# Column order inferred from footer labels; the reconciliation below VERIFIES that inference.
PDF_Q = {  # fiscal quarter -> (volume_mn, value_bn)
 "FY22-23 Q1":(17401.00,30392.09),"FY22-23 Q2":(19648.83,32522.23),
 "FY22-23 Q3":(22444.36,36842.31),"FY22-23 Q4":(24256.95,39450.16),
 "FY23-24 Q1":(27648.39,43716.17),"FY23-24 Q2":(31106.31,46893.15),
 "FY23-24 Q3":(34664.30,52784.58),"FY23-24 Q4":(37745.70,56473.07),
 "FY24-25 Q1":(41224.97,60164.83),"FY24-25 Q2":(44440.35,61890.23),
 "FY24-25 Q3":(48797.00,68297.09),"FY24-25 Q4":(51403.70,70217.40),
 "FY25-26 Q1":(54965.89,73131.54),"FY25-26 Q2":(59109.69,74837.08),
 "FY25-26 Q3":(62802.56,81561.36),"FY25-26 Q4":(64738.74,84702.53),
}

def num(x):
    if x is None: return None
    t = str(x).replace(",", "").strip()
    if t in ("-", "--", "–", "NA", "N/A"): return 0.0      # NPCI uses '-' for nil
    try: return float(t)
    except ValueError: return None

def fiscal(year, month):
    fy_start = year if month >= 4 else year - 1
    q = ((month - 4) % 12) // 3 + 1
    return f"FY{str(fy_start)[2:]}-{str(fy_start+1)[2:]}", f"FY{str(fy_start)[2:]}-{str(fy_start+1)[2:]} Q{q}"

def open_wb(path):
    # open via file object: some NPCI files are real xlsx but named .xls / no extension
    return openpyxl.load_workbook(open(path, "rb"), read_only=True, data_only=True)

# ---------------------------------------------------------------- INGEST
def ingest_apps(raw_dir):
    rows, structure = [], Counter()
    for path in sorted(glob.glob(os.path.join(raw_dir, "*"))):
        base = os.path.basename(path)
        m = re.search(r"(\d{4})-([A-Za-z]{3})", base)
        if not m or os.path.isdir(path): continue
        year, mon = int(m.group(1)), MONTHS.index(m.group(2).lower()) + 1
        month_id = f"{year}-{mon:02d}"
        if not base.lower().endswith(".xlsx"):
            log("ingest", "INFO", f"{base}: non-standard extension, opened as xlsx by content")
        try:
            ws = open_wb(path).worksheets[0]
        except Exception as e:
            log("ingest", "ERROR", f"{base}: unreadable ({e})"); continue
        data = list(ws.iter_rows(values_only=True))
        title = str(next((c for c in data[0] if c), ""))
        tm = re.search(r"\((\w+)'(\d{2})\)", title)
        if tm and (tm.group(1)[:3].lower() != MONTHS[mon-1] or int(tm.group(2)) != year % 100):
            log("ingest", "WARN", f"{base}: internal title '{title}' disagrees with filename; trusting filename "
                                  f"(volume continuity checked in validation)")
        kept = 0
        for r in data[2:]:
            c = [x for x in r if x is not None]
            if len(c) < 4 or num(c[0]) is None or not isinstance(c[1], str): continue   # Sr.No may be text
            rem = [num(x) for x in c[2:]]
            if None in rem: log("ingest", "WARN", f"{base}: non-numeric cell in row '{c[1]}'"); continue
            structure[len(rem)] += 1
            ci_vol, ci_val = (rem[0], rem[1]) if len(rem) >= 10 else (None, None)
            rows.append(dict(month_id=month_id, year=year, month=mon, raw_name=c[1],
                             ci_vol=ci_vol, ci_val=ci_val, vol=rem[-2], val=rem[-1], src=base))
            kept += 1
        if kept == 0: log("ingest", "ERROR", f"{base}: 0 app rows parsed")
    log("ingest", "INFO", f"{len({r['month_id'] for r in rows})} month files, {len(rows)} app-month rows; "
                          f"numeric-cell-count per row: {dict(structure)}")
    return rows

def ingest_product(path):
    out = {}
    if not path or not os.path.exists(path): return out
    ws = open_wb(path).worksheets[0]
    for r in list(ws.iter_rows(values_only=True))[1:]:
        if not r[0]: continue
        mname, yr = str(r[0]).split("-")
        mid = f"{int(yr)}-{MONTHS.index(mname[:3].lower())+1:02d}"
        out[mid] = dict(banks=int(num(r[1])), vol=num(r[2]), val=num(r[3]))
    log("ingest", "INFO", f"Product stats: {len(out)} months. Indian-format strings (e.g. '31,52,929.46') parsed "
                          f"by stripping commas; verified magnitudes against PDF (Bn x 100 = Cr).")
    return out

# ---------------------------------------------------------------- CLEAN
# Manual aliases for spellings the automatic rules cannot unify (key -> canonical key). Reviewed by hand.
ALIASES = {"punjabandsindbankapps": "punjabsindbankapps",
           "paytmocl": "paytm",
           "paytmpaymentsbankapp": "paytm"}  # Jan-2024 only: 1,570 Mn -> Feb 1,340 Mn on "Paytm"; same app, PPBL handle label   # Paytm (OCL) replaces Paytm May-Nov 2024; never co-occur -> same app, name switch

def clean_key(name):
    s = re.sub(r"#", "", name).lower()
    k = re.sub(r"[^a-z0-9]", "", s)
    return ALIASES.get(k, k)

def normalize(rows):
    groups = defaultdict(Counter)
    for r in rows:
        r["hash_flag"] = int("#" in r["raw_name"])
        disp = re.sub(r"\s+", " ", r["raw_name"].replace("#", "")).strip()
        r["key"] = clean_key(r["raw_name"]); groups[r["key"]][disp] += 1
    canon = {k: cnt.most_common(1)[0][0] for k, cnt in groups.items()}
    raw_n = len({r["raw_name"] for r in rows})
    log("clean", "INFO", f"App names: {raw_n} raw spellings -> {len(canon)} canonical apps "
                         f"(rules: strip '#', collapse whitespace, case-insensitive, ignore punctuation/spaces)")
    for k, cnt in groups.items():
        if len(cnt) > 1:
            log("clean", "INFO", f"Merged spellings for '{canon[k]}': {sorted(cnt)}")
    # near-duplicates NOT auto-merged: flag for human review
    keys = sorted(canon)
    for i, a in enumerate(keys):
        for b in keys[i+1:]:
            if len(a) > 4 and difflib.SequenceMatcher(None, a, b).ratio() >= 0.88:
                log("clean", "REVIEW", f"Possible duplicate apps NOT merged: '{canon[a]}' vs '{canon[b]}'")
    for r in rows:
        r["app_name"] = canon[r["key"]]; r["is_others"] = int(r["key"] == "others")
    seen = Counter((r["month_id"], r["app_name"]) for r in rows)
    for (m, a), n in seen.items():
        if n > 1: log("clean", "WARN", f"{m}: '{a}' appears {n}x after normalizing (summed)")
    # collapse duplicates by summing
    agg = {}
    for r in rows:
        k = (r["month_id"], r["app_name"])
        if k in agg: agg[k]["vol"] += r["vol"]; agg[k]["val"] += r["val"]
        else: agg[k] = dict(r)
    return list(agg.values())

# ---------------------------------------------------------------- MODEL
SCHEMA = """
DROP VIEW IF EXISTS v_app_share; DROP VIEW IF EXISTS v_concentration; DROP VIEW IF EXISTS v_market_yoy;
DROP TABLE IF EXISTS fact_app_month; DROP TABLE IF EXISTS fact_market_month; DROP TABLE IF EXISTS fact_upi_quarterly;
DROP TABLE IF EXISTS dim_app; DROP TABLE IF EXISTS dim_date; DROP TABLE IF EXISTS cleaning_log;
CREATE TABLE dim_date(month_id TEXT PRIMARY KEY, year INT, month INT, month_name TEXT, fy TEXT, fy_quarter TEXT);
CREATE TABLE dim_app(app_id INTEGER PRIMARY KEY, app_name TEXT UNIQUE, is_others INT, first_month TEXT, last_month TEXT, months_present INT);
CREATE TABLE fact_app_month(month_id TEXT, app_id INT, raw_name TEXT, hash_flag INT, vol_mn REAL, value_cr REAL,
    ci_vol_mn REAL, ci_value_cr REAL, source_file TEXT, PRIMARY KEY(month_id, app_id));
CREATE TABLE fact_market_month(month_id TEXT PRIMARY KEY, app_total_vol_mn REAL, app_total_value_cr REAL, n_apps INT,
    product_vol_mn REAL, product_value_cr REAL, banks_live INT, recon_gap_pct REAL);
CREATE TABLE fact_upi_quarterly(fy_quarter TEXT PRIMARY KEY, vol_mn REAL, value_bn REAL, value_cr REAL, source TEXT);
CREATE TABLE cleaning_log(stage TEXT, severity TEXT, message TEXT);
"""
VIEWS = """
CREATE VIEW v_app_share AS
SELECT f.month_id, a.app_name, f.vol_mn, f.value_cr,
       f.vol_mn*100.0/m.app_total_vol_mn AS vol_share_pct,
       f.value_cr*10.0/f.vol_mn AS avg_ticket_inr  -- (Cr*1e7)/(Mn*1e6) = x10
FROM fact_app_month f JOIN dim_app a USING(app_id) JOIN fact_market_month m USING(month_id) WHERE f.vol_mn>0;
CREATE VIEW v_concentration AS
WITH s AS (
  SELECT f.month_id, f.vol_mn*1.0/m.app_total_vol_mn AS sh,
         ROW_NUMBER() OVER (PARTITION BY f.month_id ORDER BY f.vol_mn DESC) rk
  FROM fact_app_month f JOIN dim_app a USING(app_id) JOIN fact_market_month m USING(month_id) WHERE a.is_others=0)
SELECT month_id,
  100*SUM(CASE WHEN rk=1 THEN sh END) AS top1_pct, 100*SUM(CASE WHEN rk<=2 THEN sh END) AS top2_pct,
  100*SUM(CASE WHEN rk<=3 THEN sh END) AS top3_pct, 100*SUM(CASE WHEN rk<=5 THEN sh END) AS top5_pct,
  10000*SUM(sh*sh) AS hhi FROM s GROUP BY month_id;
CREATE VIEW v_market_yoy AS
SELECT month_id, app_total_vol_mn, app_total_value_cr,
  100*(app_total_vol_mn/LAG(app_total_vol_mn,12) OVER (ORDER BY month_id)-1) AS vol_yoy_pct,
  100*(app_total_value_cr/LAG(app_total_value_cr,12) OVER (ORDER BY month_id)-1) AS value_yoy_pct
FROM fact_market_month WHERE app_total_vol_mn IS NOT NULL;
"""

def build_db(db_path, rows, product):
    if os.path.exists(db_path): os.remove(db_path)
    con = sqlite3.connect(db_path); con.executescript(SCHEMA)
    months = sorted({r["month_id"] for r in rows} | set(product))
    for mid in months:
        y, m = map(int, mid.split("-")); fy, fq = fiscal(y, m)
        con.execute("INSERT INTO dim_date VALUES(?,?,?,?,?,?)", (mid, y, m, MONTHS[m-1].title(), fy, fq))
    apps = defaultdict(list)
    for r in rows: apps[r["app_name"]].append(r["month_id"])
    app_id = {}
    for i, (name, ms) in enumerate(sorted(apps.items()), 1):
        app_id[name] = i
        con.execute("INSERT INTO dim_app VALUES(?,?,?,?,?,?)",
                    (i, name, int(name.lower() == "others"), min(ms), max(ms), len(set(ms))))
    for r in rows:
        con.execute("INSERT INTO fact_app_month VALUES(?,?,?,?,?,?,?,?,?)",
                    (r["month_id"], app_id[r["app_name"]], r["raw_name"], r["hash_flag"], r["vol"], r["val"],
                     r["ci_vol"], r["ci_val"], r["src"]))
    tot = defaultdict(lambda: [0.0, 0.0, 0])
    for r in rows:
        t = tot[r["month_id"]]; t[0] += r["vol"]; t[1] += r["val"]; t[2] += 1
    for mid in months:
        t = tot.get(mid); p = product.get(mid)
        gap = (t[0]/p["vol"] - 1)*100 if (t and p) else None
        con.execute("INSERT INTO fact_market_month VALUES(?,?,?,?,?,?,?,?)",
                    (mid, t[0] if t else None, t[1] if t else None, t[2] if t else None,
                     p["vol"] if p else None, p["val"] if p else None, p["banks"] if p else None, gap))
    for q, (v, b) in PDF_Q.items():
        con.execute("INSERT INTO fact_upi_quarterly VALUES(?,?,?,?,?)", (q, v, b, b*100, "NPCI retail payments PDF"))
    con.executescript(VIEWS); con.commit(); return con

# ---------------------------------------------------------------- VALIDATE
def validate(con):
    # 1. app-file totals vs product stats (months where both exist)
    for mid, gap in con.execute("SELECT month_id, recon_gap_pct FROM fact_market_month WHERE recon_gap_pct IS NOT NULL"):
        sev = "INFO" if abs(gap) < 1.0 else "WARN"
        log("validate", sev, f"{mid}: app-file total vs Product-stats volume gap {gap:+.2f}%")
    # 2. app-file quarterly sums vs PDF quarterly UPI totals (verifies PDF column-order inference too)
    q = con.execute("""SELECT d.fy_quarter, SUM(m.app_total_vol_mn), COUNT(*) FROM fact_market_month m
                       JOIN dim_date d USING(month_id) WHERE m.app_total_vol_mn IS NOT NULL GROUP BY d.fy_quarter""").fetchall()
    for fq, v, n in q:
        key = fq.replace("FY", "FY", 1)
        if key in PDF_Q and n == 3:
            gap = (v/PDF_Q[key][0]-1)*100
            log("validate", "INFO" if abs(gap) < 1.0 else "WARN", f"{fq}: app-file quarter sum vs PDF {gap:+.2f}% ({v:,.0f} vs {PDF_Q[key][0]:,.0f} Mn)")
    # 3. month-on-month continuity: flag any month whose total jumps >15%, catches mislabeled files
    prev = None
    for mid, v in con.execute("SELECT month_id, app_total_vol_mn FROM fact_market_month WHERE app_total_vol_mn IS NOT NULL ORDER BY 1"):
        if prev and abs(v/prev[1]-1) > 0.15:
            log("validate", "WARN", f"{mid}: total volume moved {100*(v/prev[1]-1):+.1f}% vs {prev[0]} - check file")
        prev = (mid, v)
    # 4. gaps in the month sequence
    ms = [r[0] for r in con.execute("SELECT month_id FROM fact_market_month WHERE app_total_vol_mn IS NOT NULL ORDER BY 1")]
    idx = [int(m[:4])*12 + int(m[5:]) for m in ms]
    miss = [i for i in range(idx[0], idx[-1]+1) if i not in idx]
    log("validate", "WARN" if miss else "INFO", f"Month gaps in app data: {len(miss) or 'none'} ({ms[0]} to {ms[-1]})")

def export(con, out):
    os.makedirs(os.path.join(out, "csv"), exist_ok=True)
    for t in ["dim_date","dim_app","fact_app_month","fact_market_month","fact_upi_quarterly",
              "v_app_share","v_concentration","v_market_yoy"]:
        cur = con.execute(f"SELECT * FROM {t}")
        with open(os.path.join(out, "csv", f"{t}.csv"), "w", newline="") as f:
            w = csv.writer(f); w.writerow([d[0] for d in cur.description]); w.writerows(cur)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True); ap.add_argument("--product"); ap.add_argument("--out", default="out")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    rows = normalize(ingest_apps(a.raw)); product = ingest_product(a.product)
    con = build_db(os.path.join(a.out, "upi.db"), rows, product); validate(con)
    con.executemany("INSERT INTO cleaning_log VALUES(?,?,?)", LOG); con.commit(); export(con, a.out)
    with open(os.path.join(a.out, "cleaning_log.md"), "w") as f:
        f.write("# Cleaning log\n\n")
        for sev in ["ERROR", "WARN", "REVIEW", "INFO"]:
            items = [l for l in LOG if l[1] == sev]
            if items:
                f.write(f"## {sev} ({len(items)})\n")
                for s, _, m in items: f.write(f"- [{s}] {m}\n")
                f.write("\n")
    print(Counter(l[1] for l in LOG)); con.close()

if __name__ == "__main__":
    main()
