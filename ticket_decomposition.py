#!/usr/bin/env python3
# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""
Decompose the fall in UPI average ticket size into
  within-app shrinkage : each app's own ticket change, weighted by its END-period share
  mix shift            : share moving between apps, measured against the average START ticket
Uses only apps present in both months (shares renormalised to those apps).
Run: python ticket_decomposition.py --db out/upi.db
"""
import argparse, sqlite3

def run(con, start, end="2026-09", top=4):
    rows = con.execute("""
        WITH m AS (SELECT month_id, app_total_vol_mn v FROM fact_market_month WHERE month_id IN (?,?)),
        x AS (SELECT d.app_name, a.vol_mn/ma.v s0, b.vol_mn/mb.v s1,
                     a.value_cr*10.0/a.vol_mn t0, b.value_cr*10.0/b.vol_mn t1
              FROM fact_app_month a
              JOIN fact_app_month b ON a.app_id=b.app_id AND b.month_id=?
              JOIN dim_app d ON d.app_id=a.app_id
              JOIN m ma ON ma.month_id=? JOIN m mb ON mb.month_id=?
              WHERE a.month_id=? AND a.vol_mn>0 AND b.vol_mn>0)
        SELECT * FROM x""", (start, end, end, start, end, start)).fetchall()
    S0, S1 = sum(r[1] for r in rows), sum(r[2] for r in rows)
    rows = [(n, s0/S0, s1/S1, t0, t1) for n, s0, s1, t0, t1 in rows]      # matched apps only
    T0 = sum(s0*t0 for _, s0, _, t0, _ in rows); T1 = sum(s1*t1 for _, _, s1, _, t1 in rows)
    out = [(n, s1*(t1-t0), (s1-s0)*(t0-T0)) for n, s0, s1, t0, t1 in rows]
    W, M = sum(o[1] for o in out), sum(o[2] for o in out)
    print(f"\n{start} -> {end}: ticket {T0:,.0f} -> {T1:,.0f} (change {T1-T0:,.0f})")
    print(f"  within-app {W:,.0f} ({100*W/(W+M):.0f}%) | mix {M:,.0f} ({100*M/(W+M):.0f}%)")
    print("  largest within-app:", [(n, round(w)) for n, w, m in sorted(out, key=lambda o: o[1])[:top]])
    print("  largest negative mix:", [(n, round(m)) for n, w, m in sorted(out, key=lambda o: o[2])[:3]])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--db", default="out/upi.db"); a = ap.parse_args()
    con = sqlite3.connect(a.db)
    for start in ("2024-01", "2025-09"): run(con, start)