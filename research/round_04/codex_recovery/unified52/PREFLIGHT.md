# Technical preflight record

The initial hash lock was created before the policy run. A first runner attempt
then failed on a history-row parser mismatch before it could write
`decisions.jsonl`. It had built a few in-memory decisions before the failure;
the process did not print, persist, or score them, and none were inspected.

Audit also found that the dataset had been generated before the final generator
edit, so the data and generator did not reproduce one another. The initial lock
is superseded. The panel was regenerated with the same preregistered seed and
strata from the final generator, the parser was corrected, and all artifacts
were locked again before the valid run. This technical attempt is invalid and
is not included in any metric. No method result from it was observed.
