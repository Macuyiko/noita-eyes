# Post-result proposal: bind first divergences to actual passive-partner cards

N897 passed the frozen theorem/finite audit and constructed sharp18/27-cell
prefix fixtures. It did NOT fit a full key or run a native nonce37 solver.
The following stronger structural idea was noticed AFTER that result. It
is not yet a registered/independently checked theorem or implemented CNF.
Inventory ledger and freeze a separate protocol before executing it.

## Prospective exact pair characterization

For two distinct nonces from a common root, let H_i/H_j be the visible
nonce labels and let P_i/P_j be their INITIAL PASSIVE PARTNER labels:

    nonce_head_i = root_position(H_i)
    P_i = root[(nonce_head_i + D) mod n]

P_i and P_j are distinct, since nonce heads are distinct and +D is bijective.
Consider their common body CT prefix, stopping BEFORE the first CT
difference or occurrence of H_i/H_j. Candidate exact statement:

    body head words through t are equal
       iff neither P_i nor P_j occurs in that prefix.

Their FIRST input mismatch, if any in the eligible shared prefix, must be
at the first occurrence of P_i or P_j. Later CURRENT heads may resync!
Never translate this to current-head inequality forever after a hit.

Proof route: after the initial swaps, the only possibly differing card
positions are those of H_i/P_i/H_j/P_j. Before either passive partner
appears, observed labels avoid all four, so equal card locations imply
equal inputs inductively. At the first partner appearance, that card was
passively moved in one panel and untouched in the other (active nonce
labels were excluded). Common earlier updates preserve the different
positions, forcing a mismatch exactly there. D0 gives P_i=H_i, so the
eligible prefix has no partner occurrence and both states stay equal.

This would tie opening mismatches to ROOT KEY content, rather than only
allowing one abstract death per new CT. Some head-word partition consequences
may already be implied by N897 maximal-class witnesses; the prospective
gain is coupling them to the actual passive partner identities.

## Prospective implementation on bare N869 nonce physical core

Do not import ANY ordinary-first N874/N875/N889/N895 clauses. Add7-bit P_i
proxies (n83), each conditional-equal to root[h+D] under initial nonce
selector H0_i[h] for h0..82. This costs63bits/roughly10k conditional clauses
for9 panels, rather than a lookup per entire CT alignment. A flag U_i,c is
biconditional P_i==c. A monotone hit_i,t is OR of U_i,c over the panel's
body prefix. Flags can be shared among eligible literal-prefix pairs.

For each eligible pair/shared cell t:
- if neither current hit flag is set, force current head vectors equal;
- if both previous hit flags were false but either current flag is true,
  force current heads different;
- once either previous flag is true, impose no current-head inequality.
Initial previous flags are false. Stop before a CT difference or own nonce
label; do not restart this rule on later matching islands. This exactly
targets the model's first divergence without a guessed PT equality policy.
All physical clauses/variables/states remain an immutable prefix.

The sharp two-body-cell N897 fixture is a required resync test: compare a
normal panel(36,36) to nonce82's(0,36). Both emit[66,5]. P_82=66 causes the
first mismatch, and the next heads are equal again. Compare nonce81's
(36,0), whose P_81=5 causes the first mismatch at the second body cell.
The nonce-label premise-negative control also guards stopping eligibility.

## Related untested reference-stream corollary

Start a VIRTUAL deck by rotating the root by S WITHOUT its nonce swap.
For a group sharing a body prefix disjoint from all its nonce labels,
every panel whose P_i is absent from that prefix has the same input word
as this reference deck: the two initial decks differ only at H_i/P_i,
neither of which is emitted. If distinct-prefix-count<m, at least one
such panel exists; hence the reference can encode the common prefix with
legal body heads. For actual B6 first5distinct labels this would guarantee
one specific root-derived reference word, not an arbitrary singleton.
Could later encode a5-state virtual chain, but first test the simpler
root-partner/first-divergence relation independently. No virtual chain
has been fitted or claimed here.

## Next prospective sequence

1 Freeze/prove/audit the exact pair statement with all small physical
literal-prefix traces including repeats/zero/wrapped offsets, and explicit
first-mismatch-then-resync controls. Check root label equivariance.
2 Encode on bare N869physical engine; complete tiny SAT root projections
must preserve header-double legality, body-double exclusion and all known
prefix outliers. Exact every added clause/source/key/state audit.
3 Freeze one fullnonce83D36S1/bodyK37 control, initial nonce heads37..45,
first-common-unused-token actual54opening constructor, one seed/no repair.
Pinned16Kissat/Horde12CPU24GiB600soft660outer, exact full83 key/head gate
before target fit. This new inference/initialization/K37 parameter differs
from old N869D33S8K41 mixed-portfolio UNKNOWN; do not erase that result or
claim an isolated speedup. Prefix fixtures18/27cells are not recovery.
