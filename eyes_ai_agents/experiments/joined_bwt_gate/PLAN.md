# Joined-panel cyclic BWT format gate

One explicit gap left by N260: joined panels rather than one last column per
panel. N248's already inspected marker trail motivates a concrete assembly,
but does not establish a body decoder or historical intent. Freeze two orders:
engine E1,W1,E2,W2,E3,W3,E4,W4,E5; recorded trail E5,E1,W1,E2,W2,E3,W3,E4,W4.
They are cyclic rotations, not independent discoveries. No other permutations,
rotations, reversals, trimming, MTF layer or numeric alphabet ordering is tried.
For each order h0all first symbols ordinary, h1omit exactly each first symbol.
Full1036 sole corpus loaded; candidate column1036/h0 or1027/h1, no panel reset.

Model: that joined numeric0..82 sequence is exactly the last column of one
ordinary cyclic Burrows-Wheeler transform under numeric ascending collation,
with any primary row. No sentinel inserted. If symbol-count GCD=1, a valid
preimage must be primitive: any repetition multiplicity divides every count.
The stable LF map must then have one cycle of full length; this condition is
also sufficient. Multiple LF cycles exclude ALL primaries in this gcd1 case.
If GCD>1 report UNKNOWN via this gate; do not misclassify periodic plaintexts.
Passing means format compatibility, not text/key recovery or a selected primary.

Budget exactly4actual+4pinnedN242copy/bigram raw-control assemblies. No fitting,
new key/primary/readability sweep or follow-on codec variants. All target and
header result previously seen, retrospective; no blind holdout or source
probability/p-value. A matching control receives the same4tests, preserving
raw label counts/bigrams/copies; no independence or null calibration claimed.

Recovery before target: all1092ternary columns lengths1..6, naive matrix inverse
and forward rotations for every primary, checking the gcd1 LF criterion against
exact format validity. Constant6/012012periodic positives must remain UNKNOWN
by this gate, not excluded. Invalid01must reject. Two full-length83symbol known
BWT plants(1036/1027) have a unique zero, hence gcd1; exact primary roundtrip
must recover the supplied inputs. These are format mechanics, not cryptanalysis.

Independent checker uses sorted indexed occurrences versus cumulative counts
for LF; verifies every cycle edge and source-panel span/hash, and builds the
inverse rotation table for actual columns. For each candidate inverse row,
check symbol counts; any row matching counts receives full direct forward BWT
and requested-row verification. This independently checks all actual primaries.
Keep periodic recovery cases. Hash corpus/plan/code/trail/control and plant keys.
No key is fitted; all lengths and converted joined-column coordinates explicit.
Raw source coordinates zero-based/header-inclusive/half-open; joined LF indices
are separately named0based candidate-column offsets. No old workspace code.
