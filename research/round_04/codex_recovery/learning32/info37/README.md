# #0037 · Reproduction and provenance

Run from learning32 with the interpreter in its README. No cluster access required.

```bash
py=../../../../.venv-pc17/agent19/stratus/.venv/bin/python
sha256sum -c info37/manifest.sha256
(cd info37 && sha256sum -c lock)
sha256sum -c info37/fold2.lock
"$py" -B bottleneck37.py | diff - bottleneck37.txt
"$py" -B eval37.py | diff - info37/cells
"$py" -B evidence37.py | diff - info37/followup
```

Use followup only for exploratory analysis. evidence and evidence2 are intermediate stdout, evidence2 interrupted by nonexistent always arm, fixed in followup. fold.lock predates the missing itertools.combinations import correction. No predictions existed at that point. fold2.lock is the executed version. Protocol and native model lock were fixed before collecting data. Source scripts read only features at inference. Splitting and scoring use held-out metadata. No seed or optimization in #37. Model fit and grammar inherited from #35.

For exact fresh offline reproduction in a separate empty output tree with sibling inputs and dependencies, run factorial37.py in learning32 and score.py in info37 (requires raw/ and model.json). freeze.py was invoked from learning32 with PYTHONPATH=. before collection. Do not rerun collection. created.log lists the 12 newly created namespaces on stratus28evidence. No secrets stored. Raw evidence contains route, payload, response code, error and status projection, not full HTTP credentials or headers. Collection only POST/GET. Prefixes are dependent. decisions.json columns background, input, horizon, observed, copy, bend, fixed, target. folds.json columns cell, evaluator ID, training slopes, predictions. cells gives correct / harm / abstention per 60 case equivalents. followup native rows give distinct, conflicting, ceiling, entropy followed by singleton, MAP correct, MAP harm.
