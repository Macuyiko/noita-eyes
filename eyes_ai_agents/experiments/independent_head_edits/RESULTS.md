# N357: independent-head output-only E1/W1 edit bound is six

**The output-only relaxation needs at least SIX edits between E1 and W1.**
Four insertions alone cannot explain the pair, even under this more flexible
independent-head model. Six is exact for the relaxation, not necessarily
attainable by a shared83-card cipher key. No plaintext or edit location is
identified.

The result holds both for full raw[0:n) readouts (99/103cells) and for explicit
raw[1:n) body readouts (98/102cells). Each input character/code chooses a fixed
permutation P and a fixed output head h, emitting D[h] before D<-D o P.
Read-after-update with a fixed head per input is absorbed into an equivalent
read-before head. Different characters may share the same P and use different
heads. Arbitrary initial decks and alphabet sizes are allowed.

Identical consecutive codes preserve the relative card-label bijection and
therefore produce isomorphic output runs. The output immediately BEFORE such
a run need not obey that map: it may have used different heads. Every edit
was allowed to reset the map freely. This produces a necessary alignment
relaxation, not a construction of common physical permutations/heads.

N353is unchanged. It counts ordinary-deck transitions after a named entering
top card; that entering-cell condition contributes to its separate eight-edit
bound. Here the named first cell is an output, with an unobserved earlier
state; only matching output runs constrain the relative map. Both the output
rule and entering-cell convention are explicit, so six must not be substituted
into N353's differently framed conclusion or eight generalized to all XGAK.

If plaintext characters deterministically select the same(P,h)pair every time,
the lower bound applies to character edits. If one plaintext character can
randomly or state-dependently choose different pairs, it only bounds changes
to chosen encoder codes; it is not an unconditional plaintext edit distance.
This distinction is separate from different characters sharing a permutation.

One attaining relaxed path uses two substitutions and four W1 insertions.
Those positions are arbitrary choices of the dynamic program, not inferred
real changes. The full graph includes every shift, insertion, deletion and
substitution placement on this ONE pair. It has no optimizer, edit cap,
timeout or UNKNOWN outcome. No further pair/head/key/source sweep was added.

The one pinned N242control has minimum eight under both framings. It retains
raw counts, bigrams and repeated-fourgram multiplicities, not the entire
cross-panel alignment structure. Six versus eight on one control is not a
significance estimate, independent replication or identification of XGAK.

Before target evaluation, all961pairs of binary traces of lengths0..4agreed
with a stepwise partial-map edit automaton. Six fresh full-nine-shape fixtures
used37distinct output heads and two shared update permutations (83cycle and
adjacent swap), with random input categories and initial decks. W1's input
word was E1's word with four inserted inputs after the first. All12fixture/
framing queries recovered minimum four. No no-double, coverage or language
conditioning was imposed on the fixtures. This is structural alignment
calibration, not recovery of a plaintext, key or historic mechanism.

The independent checker imports no producer. It uses previous-occurrence
distances for every maximal isomorphic run, checks all3864764legal-edge
potential inequalities across16grids, and directly verifies each attaining
path. The lower-potential and upper-path certificates prove the exact relaxed
minimum. A separate inverse-position simulator replays all6216fixture outputs
and verifies inserted-input positions, supplied key hashes and input bindings.
All checks PASS.

The full sole1036-cell corpus is unchanged and retained. Only full E1/W1 traces
supply target constraints; all other panels are present in fixture shapes.
All target data were preexposed. This is a descriptive conditional bound,
not a fitted language model, blind holdout or prediction of new ciphertext.

Canonical coordinates are zero-based, header-inclusive, half-open. Stored
path coordinates are consumed output counts relative to raw_start0or1; add
that start to obtain canonical raw positions. Matching k outputs covers
raw[start+i:start+i+k), with NO preceding entering-state cell included.

Result SHA256:
6a734ee6713d8cdf7dac3d770e0bf51a8ffb8fa4c9a20f23f091f18b305f65be.
Checker SHA256:
5a2a41ff7ccd1d83cabfdb605a5e876c0e748914ada3f989ac06f4f3f55e9ccc.
Exact corpus/control/code/plan/key hashes, all grids and paths are retained
in result.json and check.json. No historical key, language, meaning or solution
has been recovered.

Commands:

    uv run --no-project python -X utf8 -B experiments/independent_head_edits/run.py
    uv run --no-project python -X utf8 -B experiments/independent_head_edits/check.py
    uv run --no-project python -X utf8 -B verify.py
