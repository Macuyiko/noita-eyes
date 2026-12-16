# Exact two-card tree projections add constraints but leave D33/S8/K41 open

N827 tests a new necessary projection for the SAME Naugam model, without
plaintext word hypotheses. It couples two cards through each physical swap,
shares their states at observed ciphertext-prefix nodes, and enforces different
sibling output labels choosing distinct read heads. This goes beyond the
independent-card paths in N500 and avoids a full83-card SAT fit.

All3403 unordered card-label pairs are evaluated over all6806 distinct initial
position pairs per dataset. No pair has an empty root relation in either actual
framing. Arc consistency of those relations plus exact slot matching remains
consistent. Thus **no key, plaintext or model exclusion** is obtained.

| Dataset | Pairs with restrictions beyond single-card domains | Extra forbidden position pairs | Single-card domain mass | After joint root filtering |
|---|---:|---:|---:|---:|
| Exposed source673000, external | 1398 | 81050 | 6838 | 6802 |
| Fresh source827000, included | 2760 | 216338 | 6440 | 6176 |
| Eyes, first symbol included | 1185 | 78875 | 6460 | 6429 |
| Eyes, first symbol external | 1344 | 90073 | 6838 | 6770 |

No root domain becomes a singleton. Domain mass is a sum of per-card candidate
slots, not the number/entropy of keys. Pair restrictions overlap; counts are not
independent evidence or a probability of the model. A matching in these root
domains does not prove a deck satisfying all pair relations, much less a full
physical replay. The actual31/68 additional removals are necessary deductions,
not deck recovery. These modest reductions alone do not justify another
unchanged full SAT run.

## Model and projection semantics

p83,D33,S8,K41; common arbitrary starting deck; emit deck[i], swap i/i+33,
rotate right8; input i=0..40. Both raw0 framings use every1036/1027 respective
cell. No PT word equality, language or numeric initial key is imposed.
This is one fixed parameter choice, not an all-offset exclusion.

State(a,b) stores only two tracked card positions. An output of either tracked
label fixes its read head and exact two-card successor. Another output can only
touch neither tracked card, touch A as partner, or touch B as partner. The
untouched head class has capacity equal to window heads outside{a,b,a-D,b-D};
each eligible partner-touch head has capacity1. Exact category Hall conditions
enforce distinct sibling selectors. Under K41 the untouched capacity>=37 exceeds
the maximum9siblings, giving an exact fast special case. Generic small-K Hall
logic is separately checked.

Bottom-up prefix-tree DP requires one projected successor to satisfy the whole
shared subtree. Untracked card identity is forgotten across time and between
separate pair problems. Different pair solutions can therefore disagree about
the actual deck or plaintext choices. Nonempty relations are NOT physical keys.
The full deck update is reversible; information-losing projections need not be.

All packed relations contain83x83 entries with impossible diagonal/padding bits
zero. Single-card prefix-tree projections provide a baseline. Every pair relation
is checked to lie inside the product of the two single-card domains minus its
diagonal. Initial-deck binary arc consistency and exact83-slot matching run to a
fixed point, preserving all true control positions.

## Controls, budgets and independent validation

The first control reuses exposed source673000 (1027cells). The second uses frozen
seed827000, a fresh random common deck and distinct random sibling heads in0..40,
preserving the full1036-cell target prefix topology. It has no extra word ties,
resampling or recovery hints. Both complete physical payloads replay, and the
true initial positions survive all83single-card and all3403pair problems. Recurrence
patterns are not matched; these are semantic controls, not statistical nulls.

Eight native threads,120s shared wall guard per full dataset. All runs finish,
with no timeout/partial relations: source0 11.467s, source1 12.810s,
actual included12.790s, actual external12.122s including table postprocessing.
Total producer50.102s; root filtering about2s for all four datasets. Native C
compiled with Zig0.16.0, command/source/DLL hashes in build.json. No SAT search,
key fitting, plaintext forecast, random restart or solver-budget retry.

Independent audit PASS,4.921s:

- Exact local capacity matching on2340cases versus literal head matching.
- All initial tracked states on200fixed five-/seven-card trees versus full-array
  swap/rotate enumeration with independent matching and prefix construction.
- All56400 full physical initial keys on60tiny trees;16131 valid replays all
  preserve their tracked initial positions.
- Complete source/key/input regeneration or literal replay; identical prefix
  paths checked. All6806x3403 entry counts, padding, single-domain products and
  source true position pairs checked against saved native tables.
- All332full-size single-card domains independently recomputed.80 full pair
  relations independently recomputed with NumPy:8preselected per dataset plus
  EVERY relation used by a recorded root-domain removal. This is not independent
  recomputation of all13612native full pair tables.
- Every root-pruning step independently replayed using the rechecked relations;
  slot removals and final matching independently verified. No contradiction is
  claimed from the remaining sampled-only native pair tables.

The adjacent-double negative for these universally no-double parameters rejects,
and a synthetic two-wildcard-child/one-unique-head capacity conflict rejects.
Neither is a statistical null or an actual ciphertext contradiction.

## Provenance and interpretation

Sole actual corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw coordinates zero-based/header-inclusive/half-open, payload raw-external.
All actual data and source673000 were exposed; fresh source827000 was generated
only after its seed/rule were frozen. Controls/targets use the same complete
all-pair budget and selection rule. No p-value, blind historical prediction,
language, unknown-key recovery or cipher-family conclusion. Exact input/key/
code/DLL/relation hashes in result.json/audit.json. Reproduce:

```text
uv.exe run --no-project python -B experiments/naugam_two_card_tree/run.py
uv.exe run --no-project --with numpy==2.3.4 python -B experiments/naugam_two_card_tree/filter.py
uv.exe run --no-project --with numpy==2.3.4 python -B experiments/naugam_two_card_tree/check.py
```

This supplies a verified, finite source of joint initial-position constraints.
The tested two-card relaxation is insufficient for a contradiction or identified
deck. Increasing solver time on unchanged independent-card constraints would
not address the remaining missing coupling.
