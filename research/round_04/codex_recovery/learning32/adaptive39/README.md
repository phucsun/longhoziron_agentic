# #0039 · finite observation experiment

Verify from this directory, Python 3.12, PyYAML for original replay. No cluster or network needed.

```bash
py=../../../../../.venv-pc17/agent19/stratus/.venv/bin/python
sha256sum -c lock
sha256sum -c manifest.sha256
"$py" -B evaluate.py dev | diff - dev.txt
"$py" -B evaluate.py read write | diff - results
"$py" -B levels.py | diff - levels.txt
"$py" -B replay.py
```

Do not repeat live collection. created lists only the 27 new namespaces in stratus28evidence. No workloads with pods, no cleanup performed. Each JSON record contains the namespace, API tape [role, verb, suffix, body, code, response, ms], learner selection flag, actual plan (LIST fallback if false) and terminal projection. Setup and verification are outside the policy. Goal grid is an exhaustive product in lexicographic index order of absent, blue, green. Namespace suffix random only, excluded. No random seed split. ConfigMap dev was executed with online, identical to the fitted table on this support. fit.py ran before either Service holdout. Lock SHA256 32e3cd05503f899ab10bb40ea2d45e8d16f374b1a2a9efc9763c01b1c732af67 includes all training tapes, protocol, model and evaluation. The first dev launch failed before API access due to missing sys import. Corrected before collection. No excluded trajectories. Controller node Ready, kind v1.32.2.

results columns after method: exact of 36, nonempty required of 36, exact nonempty, incorrect issued plans, mean incremental reads, mean incremental response JSON bytes, mean retained JSON bytes (oracle placeholder zero), mean incremental request ms, exact both of 9, worst correct of four. physical: selected, verified selected, verified with fallback, adverse, core ms, late list ms, recovery writes plus verification ms, core requests. Sign vectors are paired trajectory differences. levels.py is an auxiliary equivalence check with symmetric per-slot gains and early tie-break. replay.py executes the original YAML writer with captured GET bodies and common target field decoder. CPU timings vary. Neither original dry run nor RollbackTool is measured. See report for scope.
