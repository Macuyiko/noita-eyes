# N717: a hidden direction bit does not evade the colour-capacity obstruction

This extends N632's scope using the SAME ciphertext equations, not independent
new ciphertext evidence. The new model allows arbitrary nonregular movement and
extra hidden state, provided every input changes the blank's fixed balanced
binary colour by one input-specific bit. The board has83distinct tiles+blank,
42positions per colour, one emitted tile swapped with blank per input, and a
common initial board. Independently initialized hidden direction/state is allowed.

Equal inputs then have equal colour differences. Ciphertext determines the same
symbolic initial-token edges as N632; its F2matrix therefore remains necessary.
It forces65..67different initial tokens to have the same colour, exceeding42.
All payload interpretations0/1/2 fail with the three long word hypotheses;
adding the stutter preserves failure.42explicit row-combination certificates
per case exhibit43same-colour tokens, sufficient for contradiction.

| Payload offset | Three words: rank/largest colour class | Four words |
|---|---|---|
|0|72/65|73/66|
|1|72/66|73/67|
|2|72/66|73/67|

These six overlapping cases are not independent replications. Every rebuilt
matrix exactly matches the corresponding frozen N632matrix mod2; prior result
hash is bound in result.json. N632's original narrower state-dependent-movement
boundary is not silently rewritten: the fixed colour-increment condition is
the new sufficient premise proving this extension.

Concrete new cipher checked: oncycle84 with blank b,direction s, inputd1..83
emits/swaps at b+s*d and updates s*=(-1)^floor(d/2). Decode recovers the unique
offset from tile position and current direction; inverse restores board/head.
Any two states are related during equal input words by one fixed affine position
frame x->A*x+B,A=+/-1, yielding a fixed ciphertext bijection. It is reversible
and perfectly isomorphic. Commands1and3generate168head states, outside regular
84state head translations. Nevertheless its blank parity change is dmod2,
so it is excluded under the stated common-board/input-word hypotheses.

Controls: all48four-cell board/direction states,432inverse state/word cases,
20736two-state ciphertext covariance cases. Six full-shape common-board examples,
two per offset, use37offsets including1/3. Greedy input-group assignment preserves
the four word equalities and prevents immediate reversals, hence no CTdoubles;
physical prefix decoding preserves the exposed actual firstsymbols/66/5profile.
This is conditioned equation validation, not significance. Each source has a
balanced generating colour solution satisfying every equation and no false
capacity contradiction.6162payload cells replayed forward/decode/inverse.

Independent auditor imports no producer: inverse tile-position simulation,
nullspace reconstruction, all252XORcertificates/raw coordinates, literal prior
matrix agreement, head-state reachability, all source/profile/alphabet/tie and
physical inverse checks PASS. Producer0.111s,stdlibrary,no native solver or fit.

Actual sole unchanged data/corpus.json1036, zero-based/header-inclusive/half-open,
separate named payload offsets. Three long trimmed equal-input words and optional
stutter remain hypotheses, not CTobservations. Different initial tile layouts,
colour changes dependent on hidden state, silent/multiple-tile moves, different
outputs or false word hypotheses are outside scope. No language/key/plaintext or
general state-machine/GAK/XGAK exclusion follows.

- Result SHA256:37ae8df973b09949ca56d2c1cb4a08d48fc73ef0a81e0be2298b97ab86cb49ef
- Independent auditor SHA256:9758efa7676a8350c26d9ff0bc939a73a3580802360374fa230fdf73dad3e992

A viable moving-blank extension must break the applicable additive colour
quotient, not merely add a direction bit to ordinary displacement. A head whose
positions are unordered triples of nine cards is a concrete next construction:
84positions/one moving blank, with no additive position quotient forced by the
S9action. N643's fixed-hole triple-readout bound explicitly leaves moving holes
open; the proposed swap makes that distinction substantive.
