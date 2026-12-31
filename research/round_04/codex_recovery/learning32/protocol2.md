# 0033 exploratory refinement
Keep folds, prefixes, seeds, 300 updates and decoder variants of #32.
Change only the meta-objective to leave-one-out within each factual pair.
Single-row trajectories supply no label. Separate ablation only uses closest
context at test, matching context size of one used for training. Compare discrete
conditional transition counts with fallback to unconditioned displacement.
Primary hideXD, require exceeding nearest, B-MAP and the table at no higher harm.
