# One concrete 38-input local-update construction

This is a speculative independent-read-head model, not an established cipher.
83 positions consist of a connected main orbit of69 and seven pairs. There
are38 distinct heads/inputs. For j0..30 use a 3-cycle (2j,2j+1,2j+2), head2j+1.
For j0..6 swap the extra pair(69+2j,70+2j) and one main edge: (62+j,63+j) for
j<6, or(67,68) for j6; head69+2j. Read D[head] then D<-D composed with update.
Each update costs at most two transpositions. Other inputs never toggle that
pair. All heads are moved by their own updates and their inverse images lie
outside the head set, guaranteeing no adjacent output equality for any inputs.

Motivation is a compact authorable local-update rule and a modest alphabet,
not a construction hint. 38 could accommodate letters/digits/space/newline,
but no such plaintext alphabet or head mapping is adopted. Unknown common
initial card labels and arbitrary letter assignments are allowed. No key fit.

Conditional link: three primary recorded H1/H2/H3 windows are assumed identical
operation AND read-head words after histories in one conjugate state group.
Re-extract their correspondence components from full data/corpus.json. Known
component sizes68,2,13*1 imply the68 component lies in the69 orbit, while the
2-component{50,71} cannot fit there. It must be one extra pair. In this explicit
construction that pair toggles ONLY when its one head/input emits. Therefore
filtered50/71 subsequences must alternate, and their first occurrence is the
same across panels under shared reset. These are conditional necessities, not
unconditional plaintext facts. Test both h0 and external-first h1, whole panels.
No first-cell role established; no cross-panel joins.

Budget: one component computation, two fixed-pair censuses; no pair/partition
selection, source/text/key search or parameter fitting. All1036 sole corpus
cells loaded unchanged, zero-based/header-inclusive/half-open coordinates.
All data pre-exposed; no untouched split. An explicit violation contradicts
only this construction AND the three operation/head/histories premises. A pass
would prove no key/meaning. Do not infer all 38-input or all local-swap ciphers
excluded, and do not retune orbit sizes/update sharing after evaluation.

Recovery/mechanics: verify38 distinct heads, at-most-two-transposition updates,
all1444 input-pair no-double cases, exact generated point orbits, explicit
coverage word emitting all83 outputs and unique input decoding. Toggle pairs
must alternate on that known fixture. Direct corrupted pair trace detects a
negative. Sixteen global83-label renamings of all1036 actual cells must transport
the same fixed-pair query and violations. Invariance, not statistical controls.
Independent checker uses inverse-position state replay and DSU, validates
every source coordinate and correspondence, fixture keys/coverage/decoding and
input/code/plan hashes. No old code or large solver stack.
