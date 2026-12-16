# N714: repeated words leave independent position frames in this model

Under the current rotate/swap recipe with independent initial decks, the four
selected repeated-word hypotheses cannot fix one common input alphabet across
all panels. This is a model-conditional deduction and controlled counterexample,
not a claim about Noita's actual cipher or recovered plaintext.

The repeated-word graph has six components:
{E1,W1},{E2},{E3},{E4,E5,W4},{W2},{W3}. A permutation of nonpivot deck positions
conjugates the recipe to itself, renaming only the selected position in each
input (face offset unchanged). Applying one position permutation to all panels
in a component preserves all ciphertext and all four selected word equalities.
Different components can use different frames when their initial decks are free.

Concrete frozen example: take N709source0's complete N713physical construction
and swap positions1and2 only in its E2initial deck. Both complete keys exactly
replay all1027body symbols and satisfy all four equal selector words. Originally
the selectors at E2[2] and E1[14] were both3; afterward they are0and3. Thus these
two observed full input streams cannot be related by ANY one global alphabet
renaming: one old symbol would have to map to two new symbols. No frame search
or retry was used. This makes the ambiguity stronger than merely counting
different key row names.

The position-frame group alone acts freely on physical initial decks:26! choices
per component. Modulo just one common position permutation, this transformation
family has(26!)^5structural key classes (log2 about441.91). This is NOT a count
of distinct plaintexts or all cipher keys: other symmetries and unobserved inputs
remain, and only this particular common-position gauge was quotiented. The
explicit two-stream equality obstruction is the actual observed counterexample.

Independent flat3face-packet auditor verifies both keys by full forward and
inverse physical replay,2054body outputs total, all8word checks, exact predicted
selector renaming and the two-coordinate obstruction. It also exhausts2463
one-step position-frame/selector cases at2..6cards with distinct symbolic packets
and attached phases; algebraic conjugation applies to arbitrary packets.
Source, prior fit, original construction and both key hashes are bound. PASS.

Data are source708000controlled ciphertext, full nine-panel1036shape. Actual
data/corpus.json was neither altered nor substituted. Raw0based/header-inclusive/
half-open bodies[1:L); no header semantics. All source data and fitted key were
previously exposed. No recovery-accuracy or statistical significance claim.

- Original physical key SHA256:1122a975deb4b78d18d52bb7f1de88ad4cc019876506cf536a39604259e311fb
- Result SHA256:c5c834dfa635b0a8b9eda2103439b15ee35f65db2689b6ae1528525450aa3fda
- Auditor SHA256:3bf02e37f69c1cef001bf3fdf4d352bd00fabb460fdf8513ca4a1d4cccb3e6b1

Implication: adding the same four word equalities cannot by itself remove this
independent-frame freedom. A justified shared key/initial-state generation rule,
additional cross-component input information or language evidence would be
needed. None is established here. A common reset followed by the first emitted
symbol is a separately testable hypothesis, not permission to assume that
headers generate states or to inherit previous scalar/pair-model reset results.
