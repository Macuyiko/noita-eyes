# A sharp conditional eight-of-nine equality; no particular pair is forced

N875 extends N874's shared-second-output proof. Under common-root, ordinary-
first-input Naugam with universal no-doubles, nine distinct first outputs,
common second66 and third5 (neither66 nor an initial value) imply:

- All nine raw1 input positions agree (N874).
- At least eight raw2 input positions agree.
- A possible outlier differs from the majority by -D or -2D modulo n.

These are MODEL-CONDITIONAL input-position constraints, not actual letters,
an established mechanism, or generic isomorph plaintext equalities. The
proof in THEOREM.md uses the fact that only one initial swap can passively
touch card5, followed by the common second update. No PT alignment is assumed.

The bound is sharp. Ten explicit83-card roots use the ORIGINAL community
D33/rightS8 recipe and a CONTIGUOUS37-input window0..36. Every root reproduces
the actual raw[0:3) opening in ALL nine panels (27 fitted cells). One has all
third heads20; each other root has head17 in a chosen panel and0 in the other
eight. Every one of the nine possible outlier placements is constructed.
These roots are supplied to demonstrate limits of inference, not recovered
historic keys. Key/head/trace hashes are in opening_witnesses.json.

Consequently the opening alone does not force ANY named pair of raw2 heads
to agree: for each of the36 panel pairs, an opening witness makes that pair
different. The trustworthy joint statement is disjunctive: a common unknown
head with at most one exceptional panel. It cannot be replaced by arbitrarily
picking one pairwise equality to discard.

One way to express the proved constraint inside this EXACT model is:

```text
choose an unknown common head q
at most one panel has head[panel,raw2] != q
if it differs, head[panel,raw2] is q-D or q-2D (mod n)
```

No particular panel is designated by the opening. The full corpus can still
impose additional restrictions absent from this27-cell prefix.

All ten roots/words/parameters were frozen BEFORE tail diagnosis. Each was
then checked against ALL1036 cells with the same budget, no key selection or
refitting. EVERY root fails at the immediately following raw3 in EVERY panel.
There are ZERO full-corpus-compatible keys here. After a first illegal head,
continuing unrestricted inverse updates only supplies counterfactual violation
counts; those tails are not valid decoded plaintext or forecasts. All actual
data were previously exposed. The original N862 native fixed-parameter
negative/full-recovery records remain unchanged by these prefix witnesses.

Finite validation:69370 three-panel third-output cases, including9892 sharp
one-outlier cases, from all independent R on delta1 cycles3/5/7/9/11, all S,
all distinct first-head triples/common second and third outputs, identity and
fixed shuffled roots. Literal decks and independent scalar positions agree.
General arbitrary-root/offset validity rests on the proof and label-renaming
invariance, not exhaustive83-card mask/root enumeration. No SAT/search timeout.

The positive n9 control attains two equal third heads and one different.
The negative-premise n11 control preserves common reset, universal no-doubles
and the common second input, but lets the third output equal an initial value;
then all three third heads differ. Thus the label-exclusion premise matters.
These are mathematical controls, not distribution-matched statistical nulls.

All1036 sole-corpus cells loaded/hash checked; witnesses explicitly fit only
raw[0:3) per panel. Coordinates0-based/header-inclusive/half-open. No silent
truncation/substitution, p-value, named PT/language/actual key or solution.
Exact corpus/roots/words/code/output hashes in result/audit JSON. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

```text
uv.exe run --no-project python -B experiments/naugam_third_head_bound/check.py
```
