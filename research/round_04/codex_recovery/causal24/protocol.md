# DEV #0024 · frozen before collection
Single ConfigMap per method and case, controlled application capacity writer on kind.
Initial x=1,y=0,tag=0. Agent writes x=2 or 2 then 3. After each, writer reads x and
writes min(4,a*x+u) and tag=1. Shared u in 0..4 fixed across events. No-fault
twin omits agent writes only, executed after all decisions. Score final data.
Seen manual a=0 and responsive a=1 each trained on a separate matched pair
x=0,1 with common hidden u=1. Cold a=0,1 without training. Drift train 1 test 0.
OOD a=2 without training. Cross all with u=0..4 and both lengths. Report separately.
One-bit recovery at end, deterministic controller, no diagnosis or supplied target.
All policies see factual history and same optional sensor of independent demand.
Owner (also field-level three-way and direct for disjoint keys), snapshot,
learned subtraction of last input difference times first fitted slope,
set without sensor, set without training, set with adaptive observation,
always read with same inference. These are policy controls, not full STRATUS tools.
Abstention leaves entire object unchanged. Exact requires all keys equal twin.
Harm if any already correct field made wrong. Preservation on tag. Report reads,
changed keys, decision process CPU including sensor client. Compare paired counts, no IID claim.
Test whether conditional replay beats ownership on responsive cases without
harming manual cases, and whether censoring requires evidence. No E2E.
