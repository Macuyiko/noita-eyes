# Header-inclusive affine chart search with frozen key ensembles

Separate test from N647: only raw h0/header-inclusive messages, common
initial deck. This scope is chosen from the previous calibration's
computational completeness, not by fitting actual target output. It does
not repair N647's incomplete three-framing/first-key gate. h1/h2 remain open.

Model:13 cards, pair heads i<j in1..12, emit unordered identities then
0<-i,i<-j,j<-0. All66 heads and5 static auxiliary inputs allowed. Decode
eye c as v=(a*c+b)mod83, a1..82,b0..82; v0..77 lex pairs, v78..82 aux.
All6806 charts. Fixed opposite orientation/colex equivalences from N647
apply. No PT equalities, language, head alphabet cap, numeric crib or
header-dependent panel state. Shared initial state is a hypothesis.

Use train panels0/1/2/6/7/8 (673 raw cells). Same N647 exact prechecks,
then first40 pair events per panel sparse CP cap5s. If not INFEASIBLE,
enumerate full-train initial decks using N648's projected no-goods, cap
60 wall seconds/128 keys, one worker ORTools9.15.6755 seed646. Preserve
UNKNOWN. Freeze every candidate initial-key list and global set hash
before reserve3/4/5 (363 cells) decoding. Generate no new keys afterward.
Reject a chart on reserve only if its train-key enumeration is complete
and all frozen keys physically fail. Incomplete empty/surviving lists do
not prove exclusions. Report every surviving key and decoded head code.

Fresh physical source649000: random affine chart/common deck, iid71 codes,
target lengths. Same full search family, order and budgets as actual;
true chart/inputs never prioritize trials.600 total wall seconds per
dataset including construction/prechecks, native min(limit,remaining).
Only if the fresh scan is complete, includes the true initial key/chart,
and all remaining reserve-compatible keys recover the original full
input codes does actual target admission proceed. No retries, changed
caps or parameter expansion. If gate fails, actual stays unrun.

All1036 actual corpus cells retained and historically exposed. The split
is retrospective, not unseen target validation. Source truth is compared
only after ciphertext filtering; no language/p-value or historical-key
claim. Independent audit regenerates source, every chart/input binding,
raw rejection certificates, frozen lists and all positive key decodes.
Large native UNSAT/enumeration completeness remains solver-reported.
Raw zero-based/header-inclusive/half-open coordinates. Scope excludes
arbitrary charts, variable reset decks and card-changing auxiliaries.
