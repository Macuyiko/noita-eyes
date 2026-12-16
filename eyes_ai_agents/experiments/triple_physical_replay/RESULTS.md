# N733: the surviving geometry chart fails complete physical replay

**The frozen N730actual delete1 chart is NOT a physical key. Every one of4320
common initial head frames fails; even the83move relaxation fails the retained
whole-word equalities. This rejects that chart, not the surviving-policy family.**

The actual chart/key parameters were frozen before this test. Retained input
word hypotheses0/2/3: E2[40:71)~[75:106),E4[69:102)~W4[72:105),
E1[34:50)~W1[34:50). Word1(E4~E5) is dropped only as an explicit hypothesis,
not a claim about historical plaintext. All1036sole data/corpus.json processed.
Raw0based/header-inclusive/half-open, rawfirst treated as ordinary emissions.

|Fixed chart|Valid80command initialframes|83move retained-word initialframes|
|---|---:|---:|
|actual|0|0|
|source_0|1860|4320|
|source_1|2410|4320|

Every panel's head becomes independent of initial order after5..9moves for
the actual chart, before all repeated-word entry points. Thus different common
or per-panel initial head orders cannot repair this chart's entry-word failures.
This is a chart-specific result, not an initial-state exclusion for the family.

The retained windows have common input suffixes only after trimming their first
4,10,3positions respectively for this chart. These are descriptive diagnostics,
not new fitted alignments or a repaired success. Droppedword1has no nonempty
common input suffix under the tested chart. No letter mapping/plaintext claimed.

## Exact frame coverage and independent verification

Producer propagates head-order->initial-frame-bitmask groups. Known identity
triples stably partition the heads, often merging many states. Legality masks
cover ALLcells; command partitions compare EVERYaligned word cell. Illegal80
frames are propagated only to calculate the separately labelled83move
relaxation and never re-enter the80validity mask. No beam/search/truncation.

Independent auditor reconstructs states by stable sorting each initial frame
by newest-first membership-history tuples, not by merging transition states.
For a pair of cards, its most recent differing membership bit decides order;
ties keep initial order. Distinct histories imply permanently forgotten initial
order. All135360small n4/5head/word cases pass; an independent11620pair-history
check agrees. Initial preflight caught oldest-first integer priority in the
first implementation; corrected before any target/source evaluation. The model
and target parameters were not changed after a target failure.

Both full true source head frames survive, and all2072known source commands
are recovered exactly. Their legal frame counts1860/2410are ambiguity in the
initial frame, not recovered source-key uniqueness. Three full identity-frame
83move forward/decode/inverse paths cover3108cells, with known-source and
surviving-frame80replays additionally checked. An83move code check is not an
80move key or evidence for the historical mechanism.

Complete deterministic analysis 0.422s,60s/dataset budget;
no cap hit, no native optimizer, language or candidate fitting. All inputs/key
and data previously exposed; no blind prediction or statistical significance.
Both commands and independent auditor exit0. No decryption or full key found.

## Exact receipts

Actual chart SHA256 `adfd07b40b3fc540d38537e26c17dd2bdec7f35072b04d33ae94c0f3b3e670dd`;
source0chart `d698b09149b45d5bf4f04fbd1e0b558b1dfe0ed37bd529c2f15092df7fb8e35d`; source1chart `d6de43cba9d100df5c4edf44146d4d6fac6f99b62c4772d2ae4d6807270c1566`.
Full native model/witness/key/source/corpus/code file hashes in result.json.
ResultSHA256 `80a0ff188dca043ed0ec019812b9ae9615fb5e26fe9679e4de8c17e389e109e5`;
auditorSHA256 `64d549ed8fc86216e2d1df1b958686be172419c4b4dc93a37437a8d2b44bb9d4`.
Commands: `uv run --no-project python -B experiments/triple_physical_replay/run.py`
and the adjacent `audit.py`. Read PLAN.md. No old workspace executable dependency.

The next fitting model needs actual prefix head-order constraints at word entry,
plus physical input legality. Partial triple maps alone are insufficient. Adding
those constraints to the already rejected0/1/3policy cannot rescue it; the only
current surviving candidate policy is the explicitly hypothetical0/2/3geometry.
