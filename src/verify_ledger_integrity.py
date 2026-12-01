"""Re-verify the SHA-256 hash-chained audit ledger.

`verify_chain(db_path)` recomputes record_hash = sha256(prev_hash ||
payload_json) for every row and returns whether the whole chain is intact.
A demo mode copies the ledger, tampers with one historical row, and proves
the chain then fails with an immediate hash mismatch - the property that
makes the trail tamper-evident.

Run:  python src/verify_ledger_integrity.py           # verify real ledger
      python src/verify_ledger_integrity.py --tamper  # tamper demo
"""

import hashlib
import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "outputs")
LEDGER_PATH = os.path.join(OUT_DIR, "audit_ledger.db")
GENESIS_HASH = "0" * 64


def record_hash(prev_hash: str, payload_json: str) -> str:
    return hashlib.sha256((prev_hash + payload_json).encode("utf-8")).hexdigest()


def verify_chain(db_path: str):
    """Return (ok, first_bad_row). `first_bad_row` is the record_id where the
    chain first stops verifying, or None when the whole chain is intact."""
    conn = sqlite3.connect(db_path)
    rows = conn.execute(
        "SELECT record_id, payload_json, prev_hash, record_hash FROM ledger"
        " ORDER BY record_id").fetchall()
    conn.close()
    prev = GENESIS_HASH
    for record_id, payload_json, stored_prev, stored_hash in rows:
        if stored_prev != prev:  # link broken (row deleted / re-ordered)
            return False, record_id
        if record_hash(prev, payload_json) != stored_hash:  # payload edited
            return False, record_id
        prev = stored_hash
    return True, None


def tamper_demo() -> None:
    """Copy the ledger to a scratch db, alter one historical row, and show
    verify_chain immediately detects it."""
    scratch = os.path.join(OUT_DIR, "audit_ledger_tampered.db")
    if os.path.exists(scratch):
        os.remove(scratch)
    # copy file so we don't corrupt the real ledger
    with open(LEDGER_PATH, "rb") as src, open(scratch, "wb") as dst:
        dst.write(src.read())
    conn = sqlite3.connect(scratch)
    # tamper: change the payload of the 2nd row without fixing its hash
    conn.execute(
        "UPDATE ledger SET payload_json = json_set(payload_json,"
        " '$.exceptions', 0) WHERE record_id = 2 AND control_id='CTRL-01'")
    conn.commit()
    ok, bad = verify_chain(scratch)
    conn.close()
    os.remove(scratch)
    print(f"tamper demo: chain {'BROKEN at row ' + str(bad) if not ok else 'OK'}"
          f" (expected broken) -> tamper detected immediately: {not ok}")


if __name__ == "__main__":
    import sys
    if "--tamper" in sys.argv:
        tamper_demo()
    else:
        ok, _ = verify_chain(LEDGER_PATH)
        print("LEDGER INTEGRITY:", "VERIFIED" if ok else "BROKEN")
