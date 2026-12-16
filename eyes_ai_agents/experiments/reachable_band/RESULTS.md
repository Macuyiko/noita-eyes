# N92: exact reachable alphabet and a necessary endpoint constraint

Under the FIXED-INSERTION MODEL ONLY, the complete reachable raw alphabet is
the initial deck slice between the outermost active selector or insertion
position, inclusive. Cards outside that interval never move and can never be
emitted. This is a general model-conditional theorem, not an established Noita
mechanism. Empty selector support emits nothing.

Let k be insertion, S the active selector set and I the interval spanning
S union{k}. Every update moves positions only between its selected p and k,
so positions outside I stay fixed. Conversely each selected p generates a cycle
on that interval; these cycles all intersect at k. A cycle is transitive on its
support, and intersecting cycle orbits merge, giving one orbit on I. Inverses
are finite positive powers of these finite cycles. Thus any card in I can reach
an active position using a finite allowed word and then be emitted. This proves
EXACT reachability, not just an upper bound or a finite-random-sample claim.

All83labels occur in the actual full1036,body1027,fullprefix946andbodyprefix937
views. Therefore IFone shared-reset83-card fixed-insertion key is used, its
reachable interval must be the full deck. For interior insertion, BOTH endpoint
selector positions0and82must be active. At insertion0only82is forced; at
insertion82only0is forced. This does not say every panel visits every card,
and union-across-panels needs the SAMEinitial key. No raw endpoint card identity,
actual active set or insertion depth is inferred.

## Why N91's calibration needs a different future design

| N91 original plant | Maximum reachable alphabet | Full observed | Training observed |
|---|---:|---:|---:|
| 0 | 82 | 82 | 82 |
| 1 | 81 | 81 | 81 |
| 2 | 81 | 81 | 81 |
| 3 | 82 | 82 | 80 |

The four relabel controls have identical counts. Missing cards are structurally
unreachable, except two additional reachable-but-not-yet-seen training labels
in plant3. Extra observations from these SAMEkeys cannot reveal cards outside
their band. This explains the frozen83coverage failures; no seed is replaced.
N91also independently failed optimization: found46–54support versus19–21for
the known true banks. That failure is not repaired or made into success here.

Post-fit mathematical certificate: move one unreachable end card to the other
end of the initial deck, and shift insertion and all active selectors by+1or-1.
The same active card interval is simply translated. Raw output for EVERYword
is unchanged with the corresponding slot translation; the initial center label
is unchanged. The moved card changes banks, even modulo reflection. Thus N91's
full historical-bank target is not uniquely determined by those raw streams
under the unrestricted unknown-key model. Private fixed generation seeds do
select the original; they were not given to workers and are explicitly excluded
from this identifiability statement. No PRNG impossibility claim is made.

Eight explicit alternate keys replay/support all8,288source cells with every
slot shifted exactly, preserving the26active-slot count and forbidden-center
policy. These are supplied-key ambiguity witnesses, not recovered original
keys or new fits. Actual full83coverage prevents this inactive-card ambiguity.
A future calibration can justifiably condition support on full-span reachability,
but must be separately frozen and retain N91's failed gate and artifacts.

## Checks and scope

All642(n,k,S)cases n1..6includingempty/identity-only/allendpoints are exhaustively
checked over110,622permutation-orbit states. Every reachable label has an explicit
emission word. The separate inverse-position orbit implementation checks exact
orbit hashes, all saved words and outside-position invariance, rejects a damaged
real orbit artifact, and verifies source/key hashes and all ambiguity traces.
This is same-agent independent implementation and general mathematical proof,
not external replication or blind key recovery.

Original pass exited0in0.182seconds under120seconds. No key/order/letter/native
fit, ciphertext rewrite or suffix prediction. All actual1036retained, descriptive
coverage only. Source coordinates zero-based/header-inclusive/half-open; full
body/prefix views explicitly converted. Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Report:3a2d6bca5efacff3374048dfec9e078e0713543829a0144ec63e850d3341cd36.
Ambiguity:a971b723f735db6ffec62dffba4fbe12fd1b82a2974a3666b0bf7cbf6d1ef5ca.
Checker:13c922ee2c663eadae00b24583a23779662e585e624a3c704e77a462d500b0df.
Exact key/input/code hashes in reports/audit. No Noita plaintext, language,
historical mechanism/key identification, broad family exclusion or solution.
