# A simple IV swap removes the old game-book prefix obstruction

The existing63English game-book fields admit nine-passage prefix-geometry
witnesses under a simple header-selected initialization swap, for a few choices
of shared initial top card. This is a necessary relaxation only. No shared
83-position cipher key, source identity or plaintext has been recovered.

| Unchanged source profile | Initial-top labels passing the prefix relaxation | Rejected labels | UNKNOWN |
|---|---|---:|---:|
| letters | 5,66,75 | 80 | 0 |
| letters and spaces | 5,29,66,75 | 79 | 0 |
| printable, collapsed spaces | 5,29,66,75 | 79 | 0 |

These are conditional candidate sets within this source/model/profile
conjunction, not recovered key values. In particular u=66makes the test weak:
all first normalized body outputs become the nine distinct header values,
so all pairwise plaintext LCPs are zero. The source requirement reduces to
finding nine eligible starts with distinct first characters. For u=5all
pairwise LCPs are one. Neither case is identifying evidence for these books.
Witness passages may begin inside words, as allowed from the outset.

## Exact initialization relationship

Let D be the shared initial83-card deck and u=D[0]. The header h is the result
of swapping physical top with the slot holding card h, including selfswap.
This new deck equals T_(u,h) compose D, where T exchanges card labels u,h.
Every following plaintext character selects one fixed position permutation,
then emits top. Label renaming commutes with these position updates, so for
ANY complete operation word W:

    D_h compose W = T_(u,h) compose D compose W.

Thus applying the same involution to every body ciphertext cell restores the
common-initial-deck trace exactly. If distinct plaintext characters have
distinct permutation heads, exact plaintext and normalized-ciphertext longest
common prefixes must agree. This holds without choosing the deck, permutations,
26/37letter cap, plaintext language model or plaintext alignment.

N264's game-book exclusion explicitly assumed a common body reset with headers
not affecting it. It remains valid in that scope. The present result shows
that it cannot simply be inherited under even this single-swap IV mechanism.
N318's arbitrary-independent-IV witnesses remain broader and weaker. The new
survivors do not establish finite83-state/deck compatibility beyond the stated
prefix requirements. Other initialization/readout/state-dependent models are
outside this test.

## Fixed source and complete finite query

Same pinned2023source CSV,63fields and three normalizers asN264; no new text,
dictionary, edition, substring-length rule or profile was selected. Arbitrary
within-field passage starts, overlap/reuse allowed, complete body lengths
required. No crossing field boundaries. Eligible starts remain2896/4057/4295.

All83initial-top labels were tested for each profile:249head/profile cases.
Their constraints reduce to32distinct LCPgeometries, so96unique geometry/profile
decisions were solved exactly. Every case completed within the frozen soft
60second/2millionmemo-call budget; largest recorded47198calls. No timeouts,
changed fitting parameters or source expansion followed. Duplicate geometries
are identical constraints, not independent corroborations.

The full sole corpus1036cells is loaded, with raw0used as the hypothesizedIV
and1027body cells retained. The test measures LCPgeometry and full passage
lengths; it does not decode or constrain every suffix character individually.
Coordinates rawzero-based/header-inclusive/half-open. Source passage offsets
are explicitly normalized-field coordinates. All data and sources had previous
exposure; no blind predictions or held-out plaintext success is claimed.

## Validation and audit

Before actual evaluation,64small three-leaf decisions matched brute-force
all passage assignments. Eight fresh full-shaped83-card physical permutation
keys with distinct character heads and explicit IVselfswap normalized exactly
to common-deck trajectories and retained true-source prefix witnesses. Uniform
source negatives rejected. These are mechanics/logic checks, not key recovery.

Sixteen global83-label renamings of the entire corpus, including headers and
candidateu, preserve every LCPgeometry by transport. Identical constraints are
deduplicated. These are invariances, not null samples, p-values or independent
matches.

The independent checker builds target hierarchies from LCPequivalence classes,
uses Hall subset matching instead of producerDFS, independently parses and
normalizes the source, verifies all96decisions and every witness's36LCPvalues,
regenerates physical keys/fixtures, replays16432body trajectory cells by inverse
positions, and verifies all hashes/rename transports. Final PASS.

Checker-only failures were preserved: pair-name insertion-order comparison and
duplicate blank CSVheader handling. A third audit attempt's linear source scan
was deliberately interrupted at its confirmed task PID after its prohibitive
cost was identified; its source is retained and it generated no PASSreceipt.
A mathematically identical cached prefix filter replaced that scan, then all
tiny/source decisions were rerun. AUDIT_NOTE.md records this chronology. No
producer result, source, model or outcome changed.

Result SHA-256:
b1c3a68cda8fffeaeb35533eaf279d163c100b4790a8bad3186371468846154a

Checker SHA-256:
085f5846415434078e8d7bce9d3697de10ecad9122fc8756b539e35aa68caed2

Exact corpus/source/code/plan/key/input hashes and witness coordinates are in
result.json/check.json. Verify:

    uv run --no-project python -X utf8 -B experiments/book_iv_swap_prefix/check.py

The result limits the reach of an old source rejection and supplies conditional
top-card candidates. It does not identify the source, mechanism, key, language
or plaintext. The puzzle remains unsolved.
