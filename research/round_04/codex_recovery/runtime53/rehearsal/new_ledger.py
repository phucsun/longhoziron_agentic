"""Create a fresh ledger that carries the whole conservative #0048 total (usage + unresolved reservation) as spent.
The old database is opened read-only: nothing there is settled or released, and nothing is given back here."""
import os, sqlite3, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]; sys.path.insert(0, str(ROOT/'.runtime48'))
os.environ['STRATUS_BATCH_LEDGER'] = sys.argv[1]
from stratus.runtime_guardrails import PilotBatch
old = sqlite3.connect((ROOT/'.pilot48/batch.db').as_uri()+'?mode=ro', uri=True).execute('SELECT coalesce(sum(nano),0) FROM calls').fetchone()[0]
PilotBatch.create()
with PilotBatch._db() as db:
    db.execute("INSERT INTO episodes VALUES ('carried-0048')"); db.execute("INSERT INTO calls VALUES ('carried-0048','carried-0048','usage',?)", (old,))
print(PilotBatch.status())
