# External leads inspected during this restart

These are retrieval notes, NOT additions to the established ciphertext facts.
Retrieved during the 2026-10-27 session. No source below establishes a Noita
mechanism, key, plaintext or language.

## Official primary source

https://noitagame.com/press

The official press kit describes Petri Purho as a developer with board-game
work, and lists Noita's release dates and team. It does not identify an Eyes
encoding algorithm. Board-game background is not evidence for a deck cipher.

## Developer attribution quoted by a third party

https://raw.githubusercontent.com/mvelzel/eye-vibe/main/docs/forty-eighth-petri-eye-attribution-2026-07-26.md

This account quotes an April 2021 NollaArvi Discord message attributing the
"eye symbol stuff" to Petri. It links:
https://discord.com/channels/453998283174576133/626180507323072512/827647292805742683

The original Discord message/role/context has NOT been independently
authenticated in this restart. Treat the attribution as an explicit source
lead, not an inherited fact. Even correct authorship would not prove Finnish,
a cipher, or a relationship with another developer's game secret. The same
account's !Fi/358 interpretations were not validated or adopted here.

## Public practice-puzzle mechanisms

https://raw.githubusercontent.com/mvelzel/eye-vibe/main/practice-puzzles/README.md
https://raw.githubusercontent.com/mvelzel/eye-vibe/main/practice-puzzles/10-sdlwdr-05-recursive-chunks.md
https://raw.githubusercontent.com/mvelzel/eye-vibe/main/practice-puzzles/04-known-plaintext-s83-deck-swap.md

The first detailed account gives an explicit increasing-packet shuffle for a
REVISED community exercise, not the Eye Messages. It motivated the separately
preregistered N05 screen. No practice plaintext is used as a Noita crib.

The second account supplies a public base permutation and known plaintext for
a different exercise; those missing inputs are precisely why its reported
key-recovery success does not solve Noita. Neither account is author-provenance
evidence for the actual Eyes. We implemented and calibrated the N05 recipe
ourselves rather than trusting the practice solve flag.

## Search-result claims not promoted

The unsolved-puzzles aggregation labels some cipher hypotheses "confirmed".
Its summary claims do not override this repository's facts/corrections. In
particular, flat frequencies do not prove a specific cipher class, and an
arbitrary deck operation does not automatically guarantee no repeated outputs.

An attempted retrieval of the CodeWarrior0 Puzzling Stack Exchange question
https://puzzling.stackexchange.com/questions/119923/noita-eye-glyphs
returned HTTP 403. Search snippets are not a substitute for inspecting its
full assumptions and primary evidence. No result from that question was added
to the baseline in this restart.

## Public visual and storage antecedents

The cached URLs and exact response hashes in
experiments/input_provenance/resources/receipt.json support N11's comparisons.
The original Xkeeper0 gist and its mirror share one Git blob; the wiki PNGs
share exact pixels with the retained WebPs. Neither is independent game-build
authentication. The two historical wiki HTML requests failed with HTTP 403.
See experiments/input_provenance/RESULTS.md for the precise source boundary.
N12 additionally reconstructs all published storage-word boundaries with a
fixed greedy unsigned-64 rule; no separate boundary key is required.

A further bounded web lookup found this secondary historical source audit:
https://raw.githubusercontent.com/mvelzel/eye-vibe/main/docs/historical-eye-authoring-audit-2026-07-30.md
It reports comparisons against an installed executable and historical build
metadata, but the executable/extraction trace was not supplied or verified
here. Its build chronology and claimed independent observations are therefore
leads, not adopted facts. The public gist itself supplies no authoring algorithm.
Searches for developer statements yielded no newly authenticated mechanism,
key or plaintext source. Do not treat search-result "confirmed" labels as proof.

## Bounded current-solution lookup and a checked analytical clue

A later bounded lookup found no executable full-corpus solution. The wiki page
https://noita.wiki.gg/wiki/Eye_Messages?oldid=85553
(page metadata:9October2026) still describes the puzzle as unsolved. This is
the wiki's status, not proof that no private/public solution can exist.

Search surfaced "We solved the Eye Messages. The answer is42":
https://www.reddit.com/r/noita/comments/1vtc1ou/we_solved_the_eye_messages_the_answer_is_42
The page tool returned no usable body and its public JSON endpoint returned
HTTP403. The claim is unverified here, not adopted or declared disproved on
the basis of its title/snippet. No decoder was obtained. Stack Exchange access
again returned HTTP403; snippets do not authenticate developer quotes.

The original author-attributed Analytical Overview is now locally cached:
https://docs.google.com/document/d/1QeagH8TklJsd8iribMtT5LIRL91laOUU_tFcVl7OOqA/export?format=txt
Exact receipt/hash: experiments/conditional_gap/resources/receipt.json.
N15 independently reproduces its26distance-four equal pairs, then conditions
on published motifs/literal copies:15pairs are fixed by those contexts; the
remaining11do not meet the frozen99%conditional-control lead threshold.
See experiments/conditional_gap/RESULTS.md for residual enrichment, controls,
exposure and why this is not a cipher exclusion or a discovery p-value.

## Lymm's "Why 83?" construction hypothesis

The Analytical Overview's original HTML links:
https://docs.google.com/document/d/1H3dpTLw8oE5TGQLsjQEk4O9tT8B106N93AH1e5-ag2c/export?format=txt

The note offers a hypothetical puzzle-design rationale and explicitly speculative
ideas involving primitive-root powers of nonzero differences and roughly three
repeated alphabets. It does not identify an authenticated developer algorithm.
Exact source receipt/hash: experiments/primitive_difference/resources/receipt.json.

N17 tests one finite fixed repeated-alphabet construction, not those claims as
facts. Synthetic recovery passes; a frozen English-space/IV key beats all32
numeric-structure controls but produces incoherent text. No plaintext is adopted.
EQUIVALENCE.md in that experiment also proves that a discrete-log transform
followed by an arbitrary letter map merely reparametrizes N07's difference-map
family; that relabeling alone would not be a new search or independent evidence.

## Bounded follow-up to the public solution claim

The next bounded lookup again obtained no full-corpus decoder. The Reddit
`1vtc1ou` direct/JSON/old pages returned no usable body; a Jina text request
explicitly reported the underlying HTTP403. Indexed search quotes only the
arithmetic `125-83=42` and a reference to absent trigram states. These snippets
are not a recovered mechanism/key/plaintext. The complete claim remains
unverified, not disproved merely because its page was inaccessible.

## Historical W1 lattice claim audited before reuse

The read-only old workspace's `petri/ISOMORPH_LATTICE_RESULT_20261017.md`
claims independent predictions from restricted composition and describes W1
as 30-periodic. N20 confirms the actual local length33 pattern match but shows
that its three-cell composite is logically entailed by the generator itself.
It supplies no new plaintext-equality evidence. The tested global W1 body
30-shift bijection fails on a two-source-position conflict. This does not
exclude general periodic ciphers or the valid local isomorph. Source/code
hashes, exact scope and independent checks are in
`experiments/isomorph_prediction/RESULTS.md` and `sources.json`.

## Classical unequal-wheel mechanism

The cached Analytical Overview also describes a Wadsworth device in its
“Isomorphisms in select ciphers” section: unequal plain/cipher alphabets advance
together to a target plaintext symbol. It is a classical hypothesis, not a
developer clue. N22 tests a precise83-cipher-position adaptation with at most
41plaintext positions and no extra plaintext revolutions. A three-cell return
contradicts its movement bound for ANY cipher-wheel ordering. Larger/spacer-
filled wheels and other clock mechanisms are not excluded or identified.
Exact proof, coordinates, calibration and independent physical-wheel replay:
`experiments/wadsworth_bound/RESULTS.md`.

## Bounded developer-background lookup

A subsequent read-only lookup used five targeted queries about Petri Purho,
ciphers/encryption and Kloonigames, then inspected:

- https://petripurho.com/ — self-published prototype/board-game/talk inventory.
- https://www.kloonigames.com/blog/about — self-identification and game interests.
- https://www.killscreen.com/profile-petri-purho/ — Dennis Kogel's2011profile
  quotes Purho about card magic and simplicity in magic/game design.

These sources provide background, not an Eyes encoder, cryptographic key,
plaintext, cipher recipe or authenticated attribution of the Eyes algorithm.
In particular, card-magic interests do not identify a deck operation. No foreign
code was downloaded/executed, no person was contacted, and no cryptographic
family is excluded by this limited lookup's failure to find an implementation.
The original Discord authorship attribution boundary above remains unchanged.

## Bounded public-decoder lookup and explicit rotating-window prior art

A further lookup used3queries for a current full-corpus decoder, source code
or authoring clue. It inspected these actual artifacts, not just snippets:

- https://raw.githubusercontent.com/Azertinv/noita_eyes_cipher/master/cipher.py
- https://raw.githubusercontent.com/Azertinv/noita_eyes_cipher/master/scheduler.py
- https://raw.githubusercontent.com/hansborr/noita-eye-puzzle-scratchpad/main/README.md
- https://raw.githubusercontent.com/mvelzel/eye-vibe/main/docs/compiled-eye-atlas-results-2026-07-30.md

No usable full-corpus solution or authenticated authoring algorithm was
obtained. The scratchpad explicitly reports no decode; its broad impossibility/
mapping claims are not adopted here. The atlas report claims a renderer audit
against an installed executable, but that binary/extraction trace was not
provided or authenticated in this restart. It supplies no cipher key.

Azertinv's2022code is a community constructor using supplied orb texts, not an
Eyes decoder. Its active `multi_ring` path rotates a fixed arbitrary83label
field and selects from a contiguous plaintext window. The previous-output
deletion call is commented out; we did not combine that inactive alternative
with the active scheduler or retrofit N26from it. No supplied text was used
as a crib and no downloaded code was executed.

N27pins commit359a5162d76bbc51f8fc5cc30e777eb16a829091and caches source as
inert `.txt` files with hashes. Its independent domain/perfect-matching test
exactly rejects only arbitrary shared83wheel order, fixedstep0..82, common
panel phase, all first symbols included, contiguous active windowL<=41. This
does not authenticate the source as Noita construction or justify a broader
clock-cipher exclusion. See `experiments/rotating_window/RESULTS.md`.

## Primary classical coupled-alphabet reference

https://www.chaocipher.com/ActualChaocipher/Chaocipher-Revealed-Algorithm.pdf

Moshe Rubin's2010paper discloses Byrne's26letter Chaocipher algorithm and gives
a complete published test vector. It motivated N28's separately frozen numeric-
initial-left83symbol adaptation, NOT a claim about Noita authorship. The paper
is cached/read with a receipt/hash; its Perl appendix was never executed.
Both our list and independent position-array codecs reproduce the26letter
test vector exactly. N28's index41odd-alphabet insertion choice and numeric
initial cipher order remain hypotheses, not details authenticated by the paper.
No source plaintext was used as a Noita crib. See
`experiments/coupled_alphabets/RESULTS.md` for all gates, incoherent target
outputs and limited control ranks. Arbitrary-key Chaocipher is not excluded.

## Published arbitrary-key Chaocipher recovery method

https://www.uni-kassel.de/upress/online/OpenAccess/978-3-7376-0458-1.OpenAccess.pdf

Lasry(2018), chapter8only, especially8.4.1–8.4.2/Algorithm9, separates LEFT
recovery by Partial IC from the final RIGHT simple substitution. It uses the
first8letters per message and reports high success for60–80in-depth messages
in its26letter experiments; it is not automatically calibrated for Noita's
9panels/83symbols/homophony. The source agrees with N28's RIGHT-label gauge.

N29caches the source with a receipt and extracts only printed149–172/PDF
170–193. Its exact applicability audit finds59!indistinguishable arbitrary
LEFT keys from8-prefix input, and46!at the separately frozen12-depth diagnostic,
even if an oracle supplies the expanded codes. The frozen witness keys tie
on those prefixes and diverge later. This is a limit on unmodified input/
objective identifiability, NOT a Chaocipher exclusion or proof that later
data cannot recover a key. No optimizer/Noita plaintext fitting occurred.
The homophonic expanded-code collision formula also differs from character IC.
Exact proofs, controls, source/key hashes and limits are in
`experiments/chaocipher_depth/RESULTS.md`.
