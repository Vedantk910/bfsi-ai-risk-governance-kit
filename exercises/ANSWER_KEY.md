# Exercise Answer Key

All "fixed" outputs below were verified against the real seed=42 dataset in
`data/` and `outputs/`. Load `data/sample_access_events.csv` as a SQLite
table `ev` to run the SQL exercises:

```powershell
python -c "import sqlite3, pandas as pd; c=sqlite3.connect('ex1.db'); pd.read_csv('data/sample_access_events.csv').to_sql('ev', c, index=False); open('ex1.db','rb').close()"
```

(or any tool that can attach the CSV). The Python exercise runs directly.

---

## 01_broken_sod_detection.sql — the 15-minute window is in the wrong unit

The window is `<= 15 * 60 * 24` (129,600 s = one day) — it was meant to be
15 **minutes**, i.e. `15 * 60` (900 s). But the seeded create/approve gaps
are all **2–13 minutes**, so even the intended 900 s window is what the data
supports. The real trap is two-fold:

- `15 * 60 * 24` is an off-by-day error (catches pairs up to 24h apart).
- There is no second-order `hour()`-style trap here; the unit is the bug.

| Window | Pairs caught |
|---|---|
| `<= 15` s (the literal `15*60*24` collapses nothing, but `<=15` s) | **0** |
| `<= 900` s (15 min - correct) | **6** (users u01, u04, u07, u10, u13, u16) |

**Fix:** replace `15 * 60 * 24` with `15 * 60`. Expected result: the 6
seeded SoD pairs; the u09 role-conflict pair is *correctly excluded* here
because it is `update_fraud_rule` + `retrain_model`, caught instead by
CTRL-14 (role analysis), not the create/approve join.

---

## 02_broken_pii_export.sql — `hour()` does not exist in SQLite + off-by-one

Two subtle bugs in the backstop clause:

1. `hour(event_ts)` is not a SQLite function (it is DuckDB/Presto). SQLite
   raises `no such function: hour`. Use `CAST(strftime('%H', event_ts) AS INTEGER)`.
2. `> 18` excludes the 18:00 hour itself; "off hours >= 18:00" means `>= 18`.

| Variant | Rows |
|---|---|
| `hour(event_ts) > 18` only (broken backstop) | 5 (errors in SQLite before the count) |
| `CAST(strftime('%H',...)) >= 18` only | 5 (misses the 18:00 row) |
| **Fixed:** rely on the precomputed `off_hours` / `weekend` flags (or add the correct hour backstop) | **6** (E0201–E0206) |

**Fix:** `WHERE action='data_export' AND pii_records>=300 AND (off_hours=1
OR weekend=1 OR CAST(strftime('%H',event_ts) AS INTEGER)>=18)`. Expected: 6
events. The off_hours/weekend flags already encode the boundary; the hour()
backstop was redundant and both wrong.

---

## 03_broken_residual_risk.py — MANUAL on a High control must land at Medium

The `High` branch returns `"High" if status=="FAIL" else "Low"`, so a
High-inherent control that is still **MANUAL** (unverified) collapses to
**Low** — a silent under-escalation. Per the RCM formula, High + MANUAL =
Medium.

| Version | Residual distribution |
|---|---|
| Broken | High=9, **Medium=1**, Low=18 |
| Fixed | High=9, **Medium=6**, Low=13 |

**Fix:**

```python
if inherent == "High":
    return "High" if status == "FAIL" else (
        "Medium" if status == "MANUAL" else "Low")
```

The High count is unchanged (9) — that is the point of the exercise: the bug
does not show up in the top-of-funnel High figure, only in the Medium
bucket, where 5 controls are mis-rated Low instead of Medium.
