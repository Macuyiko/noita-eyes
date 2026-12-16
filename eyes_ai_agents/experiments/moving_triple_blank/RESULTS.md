# N718: reversible moving-hole construction outside old scope obstructions

A concrete new candidate mechanism is implemented. It is not a recovered Noita
cipher or an actual-data key witness. It uses nine cards and the84unordered
triples of their identities as board positions. One position is blank, the
others carry83distinct ciphertext labels. The current head is an ordered9card
deck; its first3identities give the current blank position.

Each input selects3positions, stable-extracts those cards to the front, emits
the tile at that new triple, and swaps it with the blank. Decryption locates the
emitted tile, finds its identities' positions in the current head, and recovers
the unique input. Given that input, stable extraction and the swap invert exactly.
All operations follow one short rule, not arbitrary per-letter83point tables.
The only unspecified output key is an initial permutation of83tiles on the
84position board; no letter mapping is established on the input commands.

There are83nonblank input triples. After any one of them, the old first3cards
occupy one of only3position triples:345,034,013(zero-based), according to how
many selected positions intersected012. Removing these3inputs leaves80commands
and guarantees no adjacent identical CTsymbols for ANY input stream and state.
All6400allowed two-input combinations verify the claim; it is not a language
restriction or post-hoc choice to avoid observed doubles.

Perfect isomorphism is also exact: equal input words preserve one fixed identity
relabeling between the two head decks, inducing a fixed permutation of triple
positions. The corresponding two evolving boards therefore emit words related
by one fixed ciphertext-label bijection. The converse is not established:
observed CTisomorphs remain hypothetical equal-input words when fitting Noita.

This moving-hole rule is outside N643's fixed-unavailable-triple premise. Its
relative CTmaps include evolving board permutations, not just one static S9
action preserving an omitted triple. It also avoids the balanced additive-colour
premise used by N632/N717. Two allowed extraction generators produce allS9head
permutations, certified by words for the8adjacent transpositions. For one allowed
move, the orbit of the two old/new triples is every directed edge of J(9,3),
the connected84vertex graph joining triples sharing2members. Opposite edges and
a triangle force any fixed additive colour increment to be0; connectivity then
forces constant colour. Thus no nontrivial additive position-colour quotient
of the required kind exists, for any abelian colour group.

Validation:

- Five-card analogue: all120head permutations,7allowed inputs,5880inverse
  state/word cases and705600two-head covariance cases. These use one explicitly
  defined board per head, not all possible tile boards.
- Nine-card no-double6400pairs;8explicit adjacent-transposition group words;
  all1512directed Johnson edges and a triangle/connectivity proof checked.
- Two fresh common-reset sources718000/718001, each full1036shape. Initial board
  construction conditions actual firstsymbols/common66/5opening on allowed
  prefix moves. All4shared input words are generated before encryption.
- Both sources use all83CTlabels and have no CTdoubles. Their raw isomorph-map
  components have sizes80/72(exceeding old fixed-hole triple orbit bound45).
  Their diagnostic old F2systems force75/68tokens one colour, exceeding42,
  despite valid physical histories: this is a countercontrol showing the old
  colour premise cannot be carried over, not a contradiction in this cipher.
- Independent inverse tile-coordinate auditor replays all2072full source outputs
  forward/decode/inverse and8actual9card entry-frame word pairs; it imports no
  producer. Raw components, diagnostic nullspaces, finite covariance receipt,
  group certificates, no-double theorem and all hashes PASS.

Producer1.05s,stdlibrary,no unknown-key solver or actual key fitting. Actual
data/corpus.json remains the sole unchanged1036analysis corpus; sources are
explicit controlled constructions using its shapes/profile/windows, not a
substitute corpus, significance sample or untouched validation. Coordinates
raw0based/header-inclusive/half-open; sources include firstsymbols as ordinary
emissions under the model, not established Noita header semantics.

- Result SHA256:12a8f95eafadfcfc576fc5c8f60c6b513a82ec1cae2e477ce46136c3d94e0543
- Auditor SHA256:dcaa2775af4d5d29a81238590fbb7c79e2043693f2a6c7c114559278f7684874

This is a construction path, not evidence that Noita used it. Actual key recovery,
predictive plaintext meaning and any established language remain entirely open.
The next inference can exploit literal CTtile recurrences: after a tile's previous
emission it stays at the previous blank triple until emitted again. This removes
the need to model83tile positions at every step; see NEXT.md before fitting.
