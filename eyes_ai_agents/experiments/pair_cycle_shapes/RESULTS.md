# Individual pair-action cycle shapes do not exclude the model

All1573 target auxiliary five-sets survive all four individual-map cycle
completion tests. No auxiliary choice is eliminated, no shared pair chart
is recovered, and no thirteen-card cipher history or plaintext is supplied.
This is a necessary-test result, not compatibility of the full model.

The model is an arbitrary chart of78 unordered pairs of13 cards plus a
separately preserved class of5 outputs. Each relative map acts through an
arbitrary card permutation and an arbitrary auxiliary permutation. The
four selected corrected repeated-input-word hypotheses are E2[39:71) to
E2[74:106), E4[57:90) to E5[58:91), E4[68:102) to W4[71:105), and
E1[33:50) to W1[33:50), using only offsets1..L-1. These input equalities
are hypotheses. Coordinates are raw zero-based/header-inclusive/half-open.
All1036 cells of data/corpus.json are retained and previously exposed.

For each invariant auxiliary class, each pair-label partial map is split
into closed cycles, open paths, and isolated unobserved vertices. All101
partitions of13 are enumerated; each supplies the exact induced pair-cycle
inventory. Closed observed cycles consume whole host cycles of equal size.
Open paths pack without splitting into remaining host cycles; isolated
vertices fill unused space. This is exact for single-map cycle completion,
while different maps may require incompatible label charts. That shared
chart requirement remains unresolved.

The first and second maps each permit87 vertex cycle types, independently
of the auxiliary choice. The third permits60. The stutter map permits17,
18, or19 types depending on the auxiliary choice. These are possible
completions, not identified actual permutations. No packing decision hit
the100000-node cap. No statistical or predictive claim is made.

The four reused N638 physical sources have41128,5039,8557,504 invariant
auxiliary choices, respectively; all also pass marginal completion, including
their true classes. These are already-exposed reused checks, not fresh
blind evidence or successful recovery of the chart. This test therefore
does not distinguish target and controls by auxiliary survival.

An independent audit imports no producer/helper. It obtains pair-cycle
inventories by gcd/lcm formulas, finds partial-map components through an
undirected graph, enumerates auxiliary classes via vertex combinations,
and uses capacity histograms for exact packing. It checks all56801
auxiliary records across five datasets and22947604 inventory decisions.
Memoization reuses identical signatures; these counts are not independent
replications. A further696 tiny partial maps are checked against exhaustive
label conjugations of host permutations at sizes1..6, including infeasible
cases. All checks pass.

Next work on this family must address shared pair geometry or history;
more individual cycle completions would not resolve the current obstacle.
N637/N638's transition-specific contradictions are unchanged.

Commands:

```text
uv.exe run --no-project python -B experiments/pair_cycle_shapes/run.py
uv.exe run --no-project python -B experiments/pair_cycle_shapes/audit.py
```

Exact target, reused-source, helper, plan and producer hashes are recorded
in result.json. Reused source/input/key hashes are pinned by that source
receipt. Result SHA256:
bc4400a54b1ce32f50d1674aff9764cc5c0ad7e2d4d6b19778461a0028915894.
Independent audit SHA256:
adbdc870f2f396669130da27cfa23b37ceaf64cc8a6d5ed18774ea615deae190.
The independent audit summary is audit.json.
