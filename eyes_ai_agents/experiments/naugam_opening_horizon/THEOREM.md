# A common opening has identical inputs before the first possible wrap

This is conditional on the Naugam mechanism, not a fact identifying the
Eyes cipher or any plaintext words.

Let a deck contain n unique labels. An input h in R={0,...,K-1} emits the
card at h, swaps positions h and h+D, then rotates the whole deck RIGHT S.
Assume nonnegative integer D, positive S and the **integer** inequalities

    K <= D+S <= n-K.

Do not replace D+S by its residue modulo n in these hypotheses. All panels
begin with the same root deck and distinct ordinary first inputs. Let

    L = floor((n-D-K)/S),    T = L+1.

For any group with a common subsequent ciphertext prefix, all their input
heads in raw positions1,...,L are identical, up to the end of that common
prefix. Equivalently the safe interval is raw[1:T). It is unnecessary to
assume that the common prefix excludes the initial output labels. For D>0,
none of the common outputs in that interval can have been touched by either
initial swap. In particular they cannot be initial header outputs or
initial passive-partner cards. Here “header” denotes raw0 only.

## Proof for a pair

Pairwise application gives the result for every larger group. Distinct
first outputs imply distinct first heads because labels are unique.
With D=0 the first swaps are identities, so both states remain equal
under a common subsequent input word. Uniqueness of labels forces the
same head whenever their next outputs agree. Thus only D>0 needs analysis.

Consider a card whose positions differ immediately after the two first
swaps. Before rotation those two positions have separation D or2D.
The latter case is an active/passive overlap of the two swaps. In all
cases the upper position is at most K-1+D and at least D. The integer
parameter bounds ensure no initial endpoint wraps.

Inductively assume previous post-header heads agreed. Their common
updates are bijections of positions, so a card at two different positions
has not been a previous common output: it would have had to occupy the
same active head in both states. Until its first passive capture it
therefore only rotates.

In the D-separated case a passive capture of the upper copy at h+D
would put the lower copy at h. That would emit this card in only one
panel, contrary to the common prefix. Consequently the first capture,
if any, is of the lower copy. Then the upper copy is at least2D before
rotation and at least2D+S>=D+K afterwards, strictly beyond the entire
passive partner zone D,...,D+K-1. In the2D-separated case the upper copy
is already at least2D+S>=D+K after the first rotation. It likewise cannot
be passively captured before wraparound.

Thus the upper copy always follows rotation alone and stays outside the
read window: its position is at least D+S>=K. Through raw t<=L it cannot
wrap, since

    upper_position <= K-1+D+tS <= n-1.

This changed card cannot be the next common output. An initially unchanged
card stays at equal positions under the common previous updates, and so
its shared output forces the same next input head. This closes induction.

All cards touched by either distinct initial swap have different positions
between the two states (the only possible overlap yields separation2D).
Hence none can be a common output in the horizon when D>0. The argument
does not require fresh ciphertext: a previously read card's equal positions
are preserved under the common updates. It also does not assume any named
pair's later isomorph means equal plaintext.

## Boundaries and validation

N875's83-card D33/S8/K37 opening has L=1 and a genuine third-head outlier
at raw2. Thus increasing the safe interval by one is invalid in general,
even if its shared outputs avoid the initial labels. Different initial
decks also invalidate the conclusion; a separate tiny control isolates that
premise. No universal sharpness of L for each individual parameter is claimed.

The experiment enumerates every common-prefix continuation through the
entire horizon at n5/7/9/11, every allowed K/D/S and distinct first-head
pair:560 parameter/head-pair configurations,4475 canonical prefix cases,
including111 repeated-label cases. Header labels were included in candidate
generation. A reverse-labelled root reproduces every canonical trace.
The independent auditor uses stationary card locations and separately
enumerated parameter ranges; all8950 physical prefix replays agree.

Operations depend on head positions rather than label values. A global
renaming of labels therefore commutes with every update, changes neither
head words nor equality patterns, and transports any root permutation to
the identity-root case. Finite checks validate the proof and implementation;
they are not exhaustive83-card key enumeration or a native UNSAT certificate.

For n83/K37/delta37 with D=37-S>=0, L=ceil(10/S). The first untested
setting D35/S2 has L=5. Its six-panel shared raw[1:6) opening must use one
common five-input word, rather than merely containing two surviving panels
with that word as the looser N889 bound guarantees. Which input indices or
plaintext letters those are is still unknown. Other offsets/reset models,
or the truth of universal no-doubles itself, are not established here.
