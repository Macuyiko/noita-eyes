# Concrete three-packet/face cipher and full-history chart inference

N816 tests a new physical recipe within N815's localC3 frame geometry, not
another arbitrary relative-map fit. There are28 packets of3 slots; packet0
is the pivot. Command(b,f), b1..27,f1/2, reads face f of packet b, then updates
the reference frame by packet cycle0->b->c->0, c=1+b mod27, with phase+f on
the0->b transfer only. Move the blank to that read slot and swap its tile.
54 commands, arbitrary shared initial83-tile order; no language or actual
alphabet size is inferred. Inverse heads always have phase0 whereas read
heads have phase1/2, proving universal no immediate ciphertext doubles.

Implement encrypt/decrypt/inverse-step and independently audit via induced
fixed permutations of the83 nonblank slots. Exhaust all command words up to
length5 at3packets and up to4 at4packets;32 seeded relabelled key/word pairs
check uniform isomorph covariance. Reverse every tested physical history.
This is an illustrative construction, not an established Eyes encoder.

Full-history necessary facts independent of unknown packet order: consecutive
blank locations are in different packets; successive visits to one packet
must use different physical faces, since its face origin changes only when
selected to become pivot. For every pair of consecutive visits to a slot x,
at least one of its two packet mates must occur in between. Enumerate all
84choose3 possible packets satisfying these conditions on EVERY blank path.
Combine this whitelist with N815's complete ordered-pair map-equivalence
classes and exact3-cycle propagation; branch over compatible oriented packets.
SAT is necessary partition compatibility, not full initial-order/phase/input
recovery; EXHAUSTED needs a full independently checked branch tree.

Use N814's four H1/H3/H5/S transported cases, raw0included/external and
H5full/trim, NO H2. All1036 corpus cells loaded;1027 encrypted externally.
Coordinates raw zero-based/header-inclusive/half-open. All target data/maps
exposed; no reserve forecast or null p-value. No new key fit is selected on
heldout text. Frame/action equalities remain PT hypotheses.

Budget60seconds/200000nodes per source/case. Before large work20 tiny cases
each n6/n9 compared against ALL40/2240 cyclic triple covers. Half are known
localC3 geometric/history positives, half arbitrary. Independently verify tiny
negative branch proofs and SAT history constraints.

Two fresh FULL physical sources816000/1, encrypted/external raw0 respectively,
use random initial tile keys and37 fixed selected commands (one face1 command
per nonpivot packet plus10 face2 commands).37 is a benchmark alphabet only;
actual necessary search permits all54. Direct random equality-class input
assignment enforces H1/H3/H5full/S words, no optimizer/resampling. Require all83
payload labels and all37 source commands, known-key full decode/inverse and
knownR map/history checks. UnknownR source fit must be SAT before actual.
Record whether true packet partition is recovered; compatibility alone is not
generating-key recovery. No hardness-matched/null/independent-source claims.

Independent auditor: separate flat-slot codec; physical-board transport;
direct last-visited-face history checks; ordered-pair classes by graph walks,
batch closure and complete whitelist branch-tree verification; all source
keys/PT ties/full replays and every actual SAT witness. Pin corpus/source/key/
code/input/result hashes. Register outcome and baseline-verify. This only
tests the selected-face/pivot family, not arbitrary local face mechanisms.
