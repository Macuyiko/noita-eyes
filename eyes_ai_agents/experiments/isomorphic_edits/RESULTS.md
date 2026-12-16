# N353: indels do not reduce the E1/W1 relaxed edit bound below eight

The minimum is EIGHT edits when arbitrary insertions, deletions and substitutions
are allowed between E1 and W1, under the ordinary fixed-position-permutation,
emit-top model. The result holds with raw0 as entry and with raw1 as entry.
The four-operation length difference cannot be explained by four insertions
alone. This closes an ambiguity left by N335's fixed-position eight-change bound.

This is a conditional lower bound on chosen operations, not a recovered
plaintext distance. There is no assumed language, alphabet-size cap, initial
deck equality, plaintext crib or independently established deck mechanism.
General XGAK with separately selected output heads is outside this emit-top
model. Input choices depending on hidden state need not be plaintext characters.

For identical consecutive chosen permutations, the relative card bijection
between two decks stays constant, including the entering cards. Every edited
operation was generously allowed to reset that bijection arbitrarily. The
resulting alignment relaxation has a finite acyclic graph: at each pair of
entry cells, match any isomorphic run and then take a unit-cost edit. Every
possible shift/indel placement within these two traces is included. There is
no search timeout or user-selected edit cap.

The reverse-distance potential proves no path costs less than eight; a valid
relaxed path costs eight. One stored optimal witness uses four substitutions
and four W1 insertions. Its positions are arbitrary choices among possible
relaxed witnesses, not identified changes. Compatibility of the individual
run maps does not establish one shared physical 83-card key. Even the minimum
of eight might be unattainable by a complete key.

The same search gives nine edits for the one pinned N242 control under both
entry framings. That control preserves counts, bigrams and repeated-fourgram
multiplicities but not the whole E1/W1 alignment structure. A difference of
eight versus nine on one control is not a significance estimate or positive
identification of a mechanism.

Before target evaluation, all 900 pairs of binary visible traces of lengths
one through four agreed with a separate stepwise edit/match automaton retaining
the current partial map. Six fresh 83-card/37-operation keys generated complete
nine-panel shapes; W1 had four inserted operations relative to E1. Every fixture
had relaxed optimum four under both framings. This is structural alignment
calibration, not unknown cipher-key or language recovery.

Independent verification did not import the producer. It rebuilt maximal
isomorphic runs using previous-occurrence distances, checked every first
conflict and all 3699270 legal-edge potential inequalities across 16 grids,
and directly replayed every attaining path. A separate inverse-position
implementation replayed all 6216 full-shape fixture cells and checked the
four inserted operations, supplied key hashes and all source bindings. PASS.

The sole analysis corpus remains all 1036 symbols. Only E1/W1 are compared;
no automatic wider pair or edit-budget search follows. All inputs were exposed
before this descriptive test. No blind split, new plaintext prediction,
independent replication or recovered historical meaning is claimed.

Raw coordinates are zero-based, header-inclusive, half-open. Stored path entry
coordinates are relative to the named raw-entry 0 or 1; add that entry offset
to convert them to canonical raw coordinates. Matching k operations covers
k+1 visible state cells including the entering state. Other panels are retained
in the corpus and full-shape fixtures but supply no target constraints here.

Exact corpus/control/code/plan and all supplied key/input hashes are in
result.json. Its SHA256 is
af12f8ab1e1d92e72aebd6668d5f96c1a1a99fcf02e5396309d1feee2a47046c.
Independent checker SHA256 is
d10a84629adbe9faa61eef496465d150ef03472d266ae9db971ac980c690dbf2.

Commands:

    uv run --no-project python -X utf8 -B experiments/isomorphic_edits/run.py
    uv run --no-project python -X utf8 -B experiments/isomorphic_edits/check.py
    uv run --no-project python -X utf8 -B verify.py
