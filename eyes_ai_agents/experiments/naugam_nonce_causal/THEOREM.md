# Initial passive-partner cards determine the first input divergence

This is conditional on the public full-domain nonce Naugam model. A common
root contains unique labels. Nonce H selects its root position h, emits H,
swaps h with h+D modulo n, rotates rightS, then body inputs use a fixed
read set and the same update. Nonce heads are unrestricted. D/S can wrap
or be zero. Universal no-doubles, language and plaintext ties are not used.

For two distinct nonce labels H_i/H_j define their initial passive cards

    P_i = root[(root_position(H_i)+D) mod n]
    P_j = root[(root_position(H_j)+D) mod n].

They are distinct because the nonce heads and their translated positions
are distinct. Consider their common body ciphertext prefix, stopping
BEFORE a ciphertext difference or an occurrence of H_i/H_j. Then

    whole input words through t agree
        iff neither P_i nor P_j occurred in that prefix.

Equivalently, their FIRST input mismatch is exactly the first occurrence
of P_i or P_j. Their CURRENT heads may match again afterwards.

## Proof

Immediately after initialization, the only potentially different card
positions are those of H_i/P_i/H_j/P_j. Until a passive partner is read,
the common outputs avoid all these labels. Their positions are equal,
so they require the same head. Applying the same update preserves position
agreement for the next unaffected target. This proves equality by induction
before the first passive-partner occurrence.

At the first partner occurrence the card is not either active nonce label
(those were excluded). It was therefore passively moved in one initial
swap and untouched by the other. With nonzero D its initial positions
differ. The common earlier body updates are bijections and preserve that
difference, so the heads must differ at this very cell. The entire input
words are unequal forever afterwards, regardless of later matching heads.

If D=0, P_i=H_i/P_j=H_j; these labels never occur in the eligible prefix
and the initialization swaps are identities. Both sides of the equivalence
remain true. If nonzero D makes the two initial swaps identical (possible
on an even deck), their passive partners are the opposite nonce labels;
those are likewise excluded. No exceptional case changes the statement.

## Implementation as redundant root-key channels

The full bare N869 physical formula is retained unchanged. Seven-bit P_i
proxies equal root[h+D] under each possible initial nonce selector h. A
test flag U_i,c is equivalent to P_i=c. A prefix-hit flag is the exact OR
of these tests over that panel's body prefix.

At each eligible common cell, neither CURRENT hit permits equality of
the two head vectors. Neither PREVIOUS hit but a CURRENT hit forces head
inequality. Once either previous hit is set, no current-head inequality
is imposed. The whole-word mismatch has already occurred; resyncs remain
legal. Eligibility never restarts at a later matching island or isomorph.

The N89783-card fixture has bodywords(36,36),(36,0),(0,36). For nonce81
the passive card is5 and the first mismatch is at the second output5.
For nonce82 it is66: mismatch at output66, followed by equal current
heads36 at output5. An “always different after first hit” rule would wrongly
reject this valid construction. A nonce-label-in-prefix control also shows
why the eligibility boundary is essential, including legal header doubles.

Finite validation covers4195 complete parameter/first-pair configurations
at n5/7/9 with all offsets and body continuations to depth4:262076 canonical
prefixes, with35098 cases of matching current heads after a mismatch.
Identity and reverse-labelled roots agree. An independent stationary-card
auditor validates all524152 physical prefixes and their first divergences.
These checks validate the induction and implementation, not every83-card
key by enumeration. The input updates depend on positions, so global label
renaming transports arbitrary roots to the canonical identity-root traces.

The new CNF preserves every feasible root in15480 complete tiny checks,
including header-double legality, body-double exclusion at appropriate
parameters, own-nonce stopping, and first-mismatch-then-resync. Full planted
recovery and actual-corpus results are separate evidence in RESULTS.md.
No nonce role, offset, key, plaintext or solution is historically established.
