# N42 scope: exhaustive top hypotheses, heuristic reserve fitting

The algorithm visits every possible initial raw top card H, but it does NOT
enumerate every reserve ordering or active mask. Those are still fitted by
N41's alternating exact conditional assignment/mask method. Exhaustive top
enumeration therefore does not turn a failure to find zero error into an
exclusion of the full mechanical model.

## Two exact branch rejections

With nonzero selectors, a panel's first output cannot be its initial top: a
top-equal output would require selector0. This rejection names the actual first
cell rather than treating the conventional header name as a cipher exception.
The raw target's first symbols are not assumed to encode numbers or plaintext.

For every remaining H, ciphertext determines token ownership and time residues
without knowing reserve positions. In the anchor gauge q_anchor=0, every
observed anchor residue must belong to the active mask. More than26distinct
anchor residues contradicts that particular H/cap26/nonzero model. The proof
records ALLsupporting training occurrences, not just an optimizer score.

Neither rejection uses suffixes, source letters or true keys. A different H
can give a different token table. The wrapper enumerates it rather than silently
supplying the known H from a calibration plant.

## Selection and missing truth comparisons

Every admitted top receives the same8x50branch budget. A zero-error state does
not terminate enumeration. Selection uses only minimum prefix error, lower H
on ties, then the unchanged earliest-restart/iteration branch rule.

If selected H differs from truth, there is no common82token coordinate basis:
one basis excludes true H and the other excludes selected H. The result reports
that top error explicitly and sets the conditional q-agreement diagnostic to
null rather than comparing incompatible row numbers. Exact full-key recovery
is then false. No suffix or oracle substitutes a later compatible branch.

Even selecting true H and exact normalized q on a plant does not prove global
key uniqueness. Zero-error tops in the finite traces are reported; unvisited
reserve states within any top branch are not excluded. These distinctions also
apply if several compatible initial tops appear in the frozen traces.

## Trace retention and verification

Each branch stores its ENTIREN41engine result as canonical JSON compressed with
zlib and encoded as base64. Both compressed and uncompressed content hashes and
byte counts are retained. The independent decoder checks those bindings and
canonical serialization before replay. No iteration, cost or key field is
sampled or omitted. Compression is only storage, not a reduced analysis corpus.

The independent checker regenerates every admission and uses the separate
N41position-table/inverse-token/literal-occurrence checker. Every stored global
matching gets an exact integer primal/dual certificate; every subsequent mask,
error, histogram, stream digest, budget and selection decision is checked.
This is verification of the same frozen work, not extra chosen fits.

The wrapper's600second safety check occurs BEFOREeach top branch, not inside
it. A final bounded branch can finish after that threshold. The result must
retain incomplete enumerations as UNKNOWN, never expand their budget or treat
the partial incumbent as a finished recovery gate.

The test remains synthetic-only. No result here establishes a Noita initial
top, language, letter map, source plaintext or historical construction.
