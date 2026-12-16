# Direct nine-card stable-extraction readout, compact numeric charts

N819 is DIRECT triple readout, unlike N718/N734/N789's moving84tile blank board.
State is a9card permutation. Input selects3positions other than012, emits the
label of those three card identities, then stably collects them to the front.
The emitted set occupies012, so excluding that next head prevents doubles.
84 possible CT labels are allowed; actual corpus observes83. Allowing an
unseen84th label is a model choice, not a transcription correction.

Chart family: lex/colex order of C(9,3), label c maps to rank(a*c+b)mod84,
gcd(a,84)=1,b0..83. Exactly4032 parameter triples, some card-gauge duplicates.
Same chart across panels; initial card order may be arbitrary AND different
per panel. No PT word/isomorph ties, language or contiguous plaintext alphabet.
Any finite input-head alphabet has some size K<=83; compute a necessary lower
bound on K rather than silently assuming26/37/41.

Identifying inference: stable binary collection sorts cards by reversed output
membership history. Maintain an ordered partition of cards with indistinguishable
histories. Once every class is singleton, current card order is known regardless
of initial order. Count distinct decoded heads only AFTER this synchronizing
prefix. All full corpus cells are loaded; omitted unsynchronized ranges are
explicit necessary-subset coordinates, not silent corpus truncation.

Evaluation split: floor4L/5 encrypted prefix per panel,210reserved cells, for
raw0encrypted (826train) and external (817train). Synchronization/head support
and parameter selection use prefixes ONLY. Enumerate all4032 equally; select
the first minimum-cardinality chart in lex/colex,a,b order, freeze its chart,
head alphabet and per-panel synchronized end states BEFORE reserve evaluation.
No changing score/parameters after suffix inspection. Target lower bound is
training-only and applies to every full-key candidate with any initial orders.

Two fresh FULL physical sources819000/1 use lex/colex charts, encrypted/external
raw0, random affine parameters, random initial card order and37 random heads.
No optimizer/resampling. Require all84payload labels/all37heads. Fit them with
the same complete4032-chart rule, no supplied initial order/plaintext hints.
Frozen candidate must predict ALL210reserved CT cells from source inputs with
no fitted head renaming. If either fails, stop actual fits and report gatefail.
Card-gauge-equivalent recovery is enough; no claim of unique initial key.

Budget120seconds/dataset, custom deterministic scan/no restarts. Incomplete
scan is UNKNOWN, not exclusion. Whole fits use all9panels, not a benchmark
substitution. Direct prototype forward/decode/reverse,256seededwordroundtrips
and32relabellingcovariances preflight. Independent checker uses integer binary
membership signatures, not producer ordered partitions, to reproduce every
chart's sync boundary/head set and exact minima. Different literal codec checks
source histories and frozen forecasts. Pin input/source/key/code/result hashes.
Raw coordinates zero-based/header-inclusive/half-open; local encrypted-index
sync cuts explicitly converted. All target data exposed; reserve is frozen
evaluation within this experiment, not a blind historical holdout/null p-value.
Register and baseline-verify. Arbitrary triple charts and movingblank remain open.
