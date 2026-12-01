# Contributing

This project is maintained solely by **Vedant Konde**
(<https://github.com/Vedantk910>).

- **Single-maintainer project.** There are no co-maintainers; all review,
  merges and releases are handled by the author. External contributors are
  welcome to open issues and pull requests — they will be reviewed in the
  author's capacity as sole maintainer.
- **Determinism rule:** every pipeline figure must remain reproducible from
  `seed=42`. A PR that changes any verified number must also update the
  README tables and the `tests/test_pipeline.py` assertions in the same
  change.
- **Data rule:** the dashboard must keep reading only pipeline artifacts
  (`site-react/public/data.json` → `outputs/`). No hand-typed figures.

## Local workflow

```powershell
pip install -r requirements.txt
python src/generate_audit_logs.py
python src/audit_engine.py
python src/verify_ledger_integrity.py
python -m pytest tests/test_pipeline.py -v
```
