# Prospective inference: an opening horizon before wraparound

N894 is terminal/audited: exact source894000 deck+1036 heads recovered
native120.121172s, actual D36/rightS1/K37 nativeUNSAT67.432030s. No checked
UNSAT proof and no general37-family exclusion. Do not repeat that setting.

The following is a NEW PROSPECTIVE proof argument, not yet a registered
finite test or implemented SAT channel. Check it independently before use.
Ledger text inventory found N874/N875/N889 but no opening-horizon entry.

Hypotheses: common root/unique cards/ordinary first inputs/distinct first
outputs; fixed contiguous R=0..K-1; emit head, swap h,h+D, rotate right S.
Require S>0 and K<=D+S<=p-K WITHOUT modular wrap in D+S. Thus D+K-1<p.
A panel group's entire following common ciphertext prefix avoids all its
first-output labels. Let

    T = ceil((p-D-K+1)/S).

Conjectured consequence: for raw t=1,...,T-1, every shared-prefix input
head is identical across the whole group, not merely an m-1 majority.
Also none of those shared labels was a passive partner in any initial swap.

Proof route extending N875:
Induct on common head words. A nonheader card is untouched by all first
swaps except possibly one passive initial swap at head a. In ordinary
panels its initial/root position is a+D; in that one panel it becomes a.
Before any common-update passive capture they simply rotate at those two
positions separated by D. A normal-panel capture at partner h+D would put
the exceptional card at active head h, contradicting the common output
(the card has not previously been read). So the first capture, if any,
must be exceptional. At that moment normal position is h+2D; after the
following rotation it is at least2D+S>=D+K, beyond the entire partner zone
D..D+K-1. It stays there until wraparound and cannot be touched by later
common swaps. Before raw T, even the largest initial normal position
K-1+D plus tS is <p. Its normal position is at leastD+S>=K, so it cannot
be read. Therefore a passively initial-touched card cannot be a shared
output in this horizon. Every actual shared label was initially untouched
in all panels and common prior moves preserve its equal position.

If a target label repeats, a prior common read would already imply equal
positions (common updates are bijections), inconsistent with a genuine
initial passive difference. This handles repeats without a freshness reset.
Be careful about integer, not modular inequalities, S=0, D=0, wrapped
offsets, prefixes containing header labels, and groups with equal headers.
Those must be explicitly covered or excluded in a future theorem/protocol.

For delta=K (D=K-S>=0), the claimed safe body length becomes
ceil((p-2K+1)/S). At p83/K37 this gives10,5,4,3,2 for S1..5;
at K41 only2 for S1 and1 for S>=2. This would explain why the smaller
window offers stronger opening deductions rather than only smaller CNFs.
Do not present these as established plaintext identities until audited.

Potential implementation AFTER proof and tiny complete checks: extract
eligible shared-prefix groups (including pairs), force early whole-head
equalities, and forbid each shared label c at root partner slot a+D when
the panel's first head is a. These are logical consequences, not an
arbitrary full-isomorph equality policy or named language crib. Reuse full
physical CNF as immutable prefix; independently reconstruct all added cuts.

Next useful prospective experiment: exhaustive tiny physical common-prefix
enumeration under the stated inequalities, independent stationary oracle,
premise-negative controls, then planted recovery at the FIRST unrun
front37/delta37 setting (ascending S,D gives D35/S2), with a separately
frozen source/budget. No such search or new setting was executed by this note.
