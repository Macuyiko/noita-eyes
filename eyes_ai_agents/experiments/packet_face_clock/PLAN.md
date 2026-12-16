# Finite constant-clock extension of the excluded packet-face rule

New N817 model, N816 retained unchanged. Same28 packets/3faces/83tiles+blank,
packet cycle0->b->c->0,c=1+bmod27. At EVERY step advance every packet by a
constant g in F3; additionally rotate the selected arriving packet by f.
Allow exactly f!=g. Read phase g+f is never inverse phase -g, so all54 commands
avoid immediate doubles. g0 is exactly N816; enumerate BOTH nonzero g1/2,
which are conjugate under reversal of cyclic orientation, not replications.
No later clock choices, packet-dependent schedules, or objective changes.

First exact gate: every initial blank packet is {0,a,b} with two orientations,
6806 choices. Consecutive blank locations cannot be in the same packet. Between
successive visits at blank indices j<k to a packet, phase difference is
g*(k-j)+f; since f!=g it cannot equal g*(k-j+1) mod3. Derive full symbolic blank
paths from all1036 sole-corpus cells (or1027 after explicit external raw0), and
test every oriented blank packet against every panel. A failed choice gets
an explicit violating adjacent move or consecutive-packet-visit phase edge.
If all6806 fail, exclude this model from ciphertext history alone, no PT ties.

Validate prototype encrypt/decrypt/reverse and universal head separation on
all2920 small words used in N816 for each g0/1/2. Independently flat-slot and
packet-list codecs; clock0 operations must match N816 exactly.32 key-relabel
covariance words per clock. Two fresh fullphysical sources817000/1 use g1/2,
raw0encrypted/external respectively, random83tilekeys and37 selected commands
spread over all27 packets; direct input-class assignment imposes H1/H3/H5/S
word ties only as semantic calibration. Require all83tiles/all37commands,
known-key forward/decode/reverse, true initial blank-packet orientation passes
the unknown-packet screen. No optimization/resampling. Same6806-choice screen
and first-survivor rule on controls and actual; count all survivors for audit.
A surviving packet is NOT an initial key, full partition or plaintext.

Budget60seconds per screen, unfinished UNKNOWN. If any actual screen survives,
the next registered stage is whole oriented-triple whitelist plus N815's
ordered-pair equality/3-cycle solver with the same60s/200000node budget and
fresh-source unknownR gates before actual; implement that only if needed,
without changing the just-stated clock family. A failed screen needs no such
arbitrary chart search. Independent auditor replays all6806 candidate packets
using packet visits/phase equations and checks every recorded counterexample,
using a separately derived physical-board path and codecs. Record corpus,
source/key/code/result hashes; raw coordinates zero-based/header-inclusive/
half-open, certificate blank-visit coordinates explicitly converted. Data fully
exposed, no holdout/null probability. Register outcome and baseline-verify.
