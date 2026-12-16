# N365 — finite ciphertext-memory diagnostic

Frozen before target computation. Question: do the three stored primary repetition
hypotheses require hidden memory, even without choosing arithmetic or a shuffle?
This tests a hierarchy of models, not a new language fit. No PT alignment is fact.

Model: a deterministic reversible encoder, after m observed ciphertext cells,
has state determined entirely by the previous m raw values. Its stationary
context-dependent table maps plaintext codes injectively into raw0..82. No
alphabet cap is assumed for rejection. Prefix cells [0:m) are unconstrained
initialization/warm-up, so rejection also applies to machines with unknown IVs
or prehistory that have synchronized by m. A pass is only a partial-table
realizability result, not an actual cipher key or proof of exact m-memory.
No private clock, persistent hidden register, random/state-dependent input aliases,
or lookahead in this scope. Equal PT codes have the same transition at a given
visible context; random homophone choices invalidate that premise unless equal
chosen codes, not merely equal letters, are hypothesized.

Hypotheses: H1 E2[39:71]~E2[74:106], H2 E4[57:90]~E5[58:91],
H3 E4[68:102]~W4[71:105]. In output framing corresponding cells carry equal
input codes. In entry framing only [start+1:end) carry equal input codes;
the first paired cell is an observed entry state. Test each separately and
the joint three, never H4 or other source-selected windows. No equalities
between different offsets are inferred from ciphertext isomorphism alone.

For every m=0..32, build forced input equivalences from the declared alignments
and from equal (m+1)-cell raw contexts (deterministic decryption). A class
requiring two outputs from one m-context refutes the model/hypothesis conjunction.
Otherwise build the conflict graph between classes whose cells share an m-context
but have different outputs. A directly verified greedy coloring gives an explicit
upper bound on input alphabet needed by the observed partial tables; greedy
failure is not an exclusion. No chromatic minimality or language claim. The
first m cells of each panel remain present as state-initialization observations.

Falsifier: a short certificate chaining only declared input identities and
identical (m+1)-grams, then two different outputs at the same m-context. Test
the full sole corpus1036 cells with raw0-based/header-inclusive/half-open coordinates.
All values/windows already exposed. No unseen target, fitting or suffix prediction.

Budget: 2 framings x4 hypothesis sets x33 memory lengths=264 target decisions,
plus16 frozen global raw relabelings of these same decisions. These controls
preserve all relevant equality structure and MUST be invariant, not statistical
negatives/replications. No wider windows, memory ceiling changes, source-text
guesses, key recovery or time expansion after evaluation.

Before target: exhaustive tiny binary raw pairs (two equal-length panels,
length1..3), m=0..1, same inputs at every corresponding output, compare the
criterion with exhaustive reversible binary encoder tables; plus fresh full-nine
83-output/37-input known-machine fixtures m=1,2,4,8, two seeds each. Prefix m
cells are transmitted IVs; injective context tables exclude the last raw value,
giving universal no-doubles after initialization. Map each hypothesis equality
class to an arbitrary input0..36. This creates repeated-input fixtures, not
meaningful plaintext. Known machine must survive at its supplied m; no recovery
or unique-memory claim. Include hidden-state coalesce/diverge counterexample
showing why a bound cannot exclude all finite-state machines.

Independent checker: no producer imports; reconstruct equivalences with a
separate graph traversal, replay every certificate edge/path and conflict,
verify partial-table colorings, raw relabel transports, complete tiny table
oracle and given-key fixture encoding. Record input/key/code/plan/result hashes;
append concise ledger entry, update only ledger SHA, run python -B verify.py.
The previous N364 turn was progress: completed calibrated negative with audit;
this is a different structural question, not a feedback coefficient retry.
