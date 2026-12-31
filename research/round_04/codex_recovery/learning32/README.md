# #0032–36 · DEV only

From this directory, Python 3.12.16, NumPy 1.26.4. Use the existing interpreter if present. Verification reads checkpoints only.

```bash
py=../../../../.venv-pc17/agent19/stratus/.venv/bin/python
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c manifest.sha256
python3 -B reconcile.py | diff - audit.txt
"$py" -B diagnostic.py | diff - diagnostic.txt
"$py" -B counts.py | diff - valid5
for pair in r1:results1 r2:results2 r3valid:results3valid r4:results4; do
  "$py" -B evaluate.py "${pair%:*}" | diff - "${pair#*:}"
done
```

Frozen inputs remain in ../verify24 (DEV). ../active30/confirmation.jsonl and ../audit31 are used only by reconcile.py. Policy data are projected by public.py. Group is for splitting only. The evaluator alone uses twins. Offline split permits training on archived windows later in ID order. No chronology claim. Prefix sizes 12,36,all are logged order inside each training fold. R5 uses all. No paid service, model calls or live cluster.

For reproduction only in a fresh copy with empty output paths and same sibling dependencies, invoke the interpreter with -B on train.py, masked.py, worlds.py, repair.py, shape.py, robust.py in sequence. Do not rerun completed batches in place. worlds.py runs as a script because active30 also imports a module called worlds. Read protocol*.md and lock1–5 for specifications and hashes. Random seeds 0–4 in R1–2, later deterministic. r*/fold-size.json stores IDs, per-method predictions and CPU seconds, not trained networks. r5 stores lower scores, not normalized probabilities. params4 gives masked, joint, variation, bend coefficients then fold, size, K and time. parents.sha256 records transient PDF and code hashes, URLs in report #0032.

**Invalid outputs**. r3 has NaN for unsupported contexts, results3 is incomplete. repair.py substitutes the already stored uniform curve posterior only on undefined rows. Use r3valid and results3valid. Initial results5 from selective.py used boolean dot products, invalidating threshold error and harm totals. Retain for provenance only. counts.py casts weights to float before counting. Use valid5 exclusively. No prediction changed by the counting correction.

valid5 shows selected/errors/harm at thresholds 0, .5, .75, .9, .95, 1 (tolerance 1e-12) and top 53,90 with expected fractional ties, then full accuracy per law. Risk = errors/selected, undefined at zero. Score one need not imply certification. Last lines are paired wins/losses, descriptive 95% percentile ranges over 27 resampled law triples and eight sign flips. Overlap and nonrandom laws preclude inferential use. NLL clips p at 1e-12. All times exclude file I/O and differ in scope.
