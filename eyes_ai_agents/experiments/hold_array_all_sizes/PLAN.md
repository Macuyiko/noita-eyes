# Natural-size first-hit sweep of the explicit local hold array

Revisit N140's explicit26-only scope following the user's warning that37input
symbols are plausible. Do not assume any alphabet size or infer letters.
The original public hold-array proposal remains incompletely specified; these
are local executable hypotheses, not an authenticated construction.

For every m=1..41, set L=83-m active slots and m stationary hold slots. Code
p in0..m-1 emits A[p], swaps A[p] with H[p], then rotates all L active slots
left one. All83labels distinct, common arbitrary initial state reset per panel.
41is the structural maximum m<=L, not a language prior. Test ordinary first
cells h0 and separately external-first h1 with body reset. No other variants.

If a label's first output is at time t and it starts at active rank r, it has
not yet been swapped, so (r-t)modL<m. If it starts at hold rank L+p, some
release j<t must give (p-t+j)modL<m. Intersect these necessary slot domains
over panels; enforce unique initial positions by exact bipartite matching.
An empty domain or Hall deficit rejects this precise size/reset model for ALL
initial decks and inputs. A perfect matching is a relaxation, never a key.

Budget:82 deterministic domain/matching problems, no layout search or language
fitting. Evaluate full1036sole corpus cells; h1explicit1027. Raw coordinates
zero-based/header-inclusive/half-open; first-hit time t is raw index-h. Whole
corpus previously exposed, no untouched split or statistical significance.
This full-data test is separate from N140's688prefix/26-only frozen result.

Before target: exhaustive n2..5 physical words lengths0..5, all initial decks,
all valid m, every true first-hit coordinate must survive. Also41supplied-key
full-shape83-card fixtures, one per m, common reset across9panels; retain every
true initial coordinate and a full matching. Negative matching singleton-empty
and two-label/one-slot Hall cases reject; two-label/two-slot positive passes.
16global label bijections transport all82target domain problems/certificates
exactly, equal census budget; invariance only, not independent null samples.
Independent checker: forward position maps vs mutable arrays; one-token
no-earlier-emission automaton on small degrees vs algebraic domains; occurrence
lists vs running first-hit maps; audit each matching or Hall certificate and
all input/key/plan/code/result hashes. No post-result size/step/reset changes.
