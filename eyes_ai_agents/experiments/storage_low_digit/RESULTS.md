# N379 — trailing zero is discarded padding in the inspected native loop

The new community discussion raises an actual implementation question, now
answered more precisely than a generic terminator analogy. The installed native
loop divides by7 BEFORE emitting any digit. Equivalent numeric pseudocode on
these stored words (emissions later reversed) is:

    while n > 7:
        n //= 7
        emit((n % 7) - 1)

The low digit is dropped unconditionally. It is not searched for as a terminator,
and this loop does not validate that it equals0. The remaining magnitude controls
termination. This is a bounded static interpretation, not a game execution or
full formal equivalence proof of formatting/all helper callees.

E5last0x8C=140=(260)base7 emits row-end5 and up-eye1 in reverse order, then
reversal yields[1,5]. Feeding unpadded20=(26)base7 to the SAME loop loses the
row-end and gives[1]. A differently written decoder could decode unpadded26
without ambiguity. Thus the padding is required by this implementation, not
mathematically required to represent the six nonzero payload symbols.

All150 stored words have the canonical low digit0. For every word, all7 values
with the same quotient by7 fit uint64 and decode identically:1050 checks.
For the example, integers140..146, base7 suffixes260..266, give the same output.
This rules out low-digit checksum validation IN THE INSPECTED LOOP. A separate
authoring-side divisibility check would be possible but is not established here.
Its intended historical reason remains unknown; it may be a coding convention.

Raw center-eye0 is stored as1, so distinguishing trailing center eyes from integer
zeros is not the job of this extra0. The base7 shift keeps payload digits1..6
(five eyes plus newline); choosing that radix and choosing a padding digit are
separate decisions. Small0..49 tests expose n7 being skipped and invalid payload
zero behavior at n49; this is not a universal correct decoder for arbitrary
base7 digits. All actual payloads are nonzero and avoid those edge cases.

This also refines the inverse boundary. The native decoder has multiple possible
integer preimages; the supplied script's zero-filter is not an equivalent decoder
on arbitrary modified constants. On the ACTUAL zero-ending format, N373's exact
canonical reconstruction of every original constant remains valid. This does
not restore a missing key, BPE merge table or unaccounted native payload.

Evidence: retained N115 callsite bytes0x61fd20..0x61fdb6; ONE newly acquired512byte
callee atVA0xdfdc80. With literal denominator7/highhalf0, its two32bit unsigned
DIV instructions implement unsigned64 division, returning quotientEDX:EAX.
No other new callee, code path or executable was acquired/executed. Cachedhelper
instructions, decisive callsite bytes and relative targets are bound to current
PE bytes. Independent powers/digit checks cover all150 native words and1050
variants, two32bit-division arithmetic, example,50smallvalues, plan/code/input
hashes. Independent checker PASS; hashes in result.json/check.json.

Executable SHA256808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd,
the same local installed build, not authenticated historic authoring source.
All1036 canonical symbols unchanged and preexposed. Corpus coordinates raw
zero-based/header-inclusive/half-open; word indices and VAs separately named.
No cipher search, language/meaning/key recovery or historical-intent claim.
