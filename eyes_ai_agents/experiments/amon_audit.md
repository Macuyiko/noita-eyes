# N2317  |  How close was N1332?

Retrospective after exposure to the [solution](https://github.com/Amon0x/noita-eyes) and all nine panels. No held-out prediction or significance claim. Zero-based header-inclusive coordinates. Run python -B experiments/amon_audit.py. Input, deck, source and planted key hashes are in amon_audit.json. See amon_replay.json for the separate N2316 forward verification.

## Historical evidence

- N1320 swept the seed under restricted opening layouts and ordinary rotation or OMIT_PREV updates. Its exclusions do not extend to an arbitrary ordinary update.
- [N1332](p0_mechanism_agnostic_hdr9_part2/RESULTS.md) found the unique ordered tail in its reported scan. Its own follow-up examined stride 14 and rotation fits. It explicitly left the lead open. No subsequent pre-solution ledger entry I found names this seed or cites N1332. This cannot establish what ran outside the recorded work.
- N1336 D3-B moved the selected card to a fixed slot then rotated. N1343 allowed a special shuffle on spaces and move-to-back or swap plus rotation on letters. N1565 enumerated slides and faros as separate special updates. N1750's affine pair test used class-dependent maps. None entails the actual combination on every symbol.
- The solved mapping permits doubles. For p < 82 the emitted card moves to (2p+3) mod 83, so plaintext oa (11 then 25) would repeat it. Full W1S and H6 contain false equalities per N2316.

## Retrospective test

Fix N1332's deck. Both old floating-point and nearest-integer rounding give the N2316 deck hash. Reset before each panel. Use the index p of each ciphertext card as plaintext. Apply one of nine moves in amon_audit.py then deal old slot x to (a*x+b) mod 83 for all nonzero a and all b. Nine synthetic forward/inverse checks exercise the local operations. The 61,254 descriptions may include equivalent rules.

The three W1 equality hypotheses (34,64), (40,70), (41,71) leave 785, 13 and 1 descriptions successively. The survivor moves the bottom card into slot p then deals with a=2 and b=1. It passes all 60 weak hypotheses. No alphabet, language, crib or double filter was used in selection. Holding this deal fixed, moving p to the bottom scores 18/60, swapping with the bottom 1/60 and omitting the local move 0/60. The family and screens were chosen with hindsight. This measures recognition cost conditional on proposing the right family.
