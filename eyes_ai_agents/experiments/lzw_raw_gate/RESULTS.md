# Direct LZW code streams fail a raw-data gate

Canonical growing-dictionary LZW, followed by any fixed injective renaming
of its emitted codes, cannot produce these panels. Five panels contain
repeated ordered code bigrams, nine repeated pairs in total. Dropping
position0 does not remove any of them. No plaintext equality, alphabet cap,
language, guessed key or numeric interpretation of the labels is needed.
This is an exclusion of the specified direct-code model, not compression
in general or an explanation of the historical Eyes cipher.

## Explicit contradiction

E5[2:4) and E5[36:38) are both [5,49]. Let A and B be the dictionary
phrases represented by those two stable codes. At their first boundary,
LZW installs A+first(B). When the same boundary is encountered again,
that extension is already in the dictionary. Greedy longest matching
therefore cannot stop after A there. Renaming either code does not repair
the contradiction.

The algorithm being tested is the ordinary one-character initial
dictionary, greedy matching and addition of the previous phrase plus
the next phrase's first character, described in the primary authored
[Mark Nelson LZW article](https://moais.imag.fr/membres/jean-louis.roch/perso_html/COURS/Codes/documents/lzw.htm),
Figures1/3/6. The no-repeated-code-bigram implication is derived here;
it is not quoted as a theorem from that source. The KwKwK decoder case
is included by both implementations.

|Panel|Repeated ordered code pairs|
|---|---|
|W2|34,25 at26/54; 62,13 at35/66|
|E3|59,41 at24/95; 58,56 at68/117|
|E4|78,26 at66/93|
|W4|43,66 at46/75; 31,54 at83/114|
|E5|5,49 at2/36; 75,54 at4/67|

Each position is the first cell of its two-cell pair. E1/W1/E2/W3 have
no repeated code bigram, which is only a necessary-test pass, not LZW
compatibility or support for that mechanism. A bigram-preserving control
necessarily has the same obstruction; this is not a significance claim.

## Independent prefix-capacity obstruction

If K initial single-character codes and the code renaming are shared
across panels, all labels emitted at relative positions0..t must fit
among K+t possible codes. At t32, raw-first-ordinary prefixes contain76
distinct labels, hence K>=44. In the explicitly separate omit-position0
case, corresponding raw[1:34) prefixes contain77 labels, hence K>=45.
These are necessary bounds, not recovered alphabet sizes or language
claims. The repeated-pair contradiction above does not require them.

## Finite-cap corollary, recorded separately after evaluation

The original unsaturated gate is unchanged. SATURATION_NOTE.md states a
separate consequence for dictionaries that stop adding at a fixed capacity
but never clear or evict entries. A repeated pair's first occurrence must
already happen after saturation; an extension installed before freezing
would still prevent the later boundary.

For an83-entry cap, the E5 first occurrence at relative2 forces
K+2>=83, or K>=81. Omitting raw position0 puts it at relative1 and
forces K>=82. Thus freezing at83 does not rescue the small-initial-alphabet
(for example37-character) version. Capacity83 is a hypothesis motivated
by the observed range, not an established dictionary size. No saturated
key was fitted or inferred. Hidden clears, evictions, changing code naming,
prepacked bytes and other compression schemes remain outside the scope.

## Checks

Two independent encoder representations (phrase tuples and prefix tries)
and decoder round trips exhaust32767 binary texts through length14 and
29524 ternary texts through length9. All growing LZW outputs obey the
bigram lemma. A separately saved finite-cap experiment checks131068
binary/cap cases, confirming that repeated pairs first arise only after
saturation. Its exact result and hashes remain distinct from the original
gate. The independent checker verifies all actual pair positions, all
prefix union counts via first-appearance times, both saturation bounds
and full input/plan/code hashes. Audit PASS.

No fitting, source-key claim, unseen prediction or statistical comparison.
All1036 canonical cells loaded unchanged. Both position0 conventions are
explicit, all actual data previously exposed. Positions zero-based,
header-inclusive; intervals half-open.

## Source triage before the test

The bounded public-source lookup supplied no adopted new recipe. The
Azertinv scheduler/cipher files lead back to the earlier N103/N160 chain;
they were not rerun as new models. The separate
[cipher-fuzzer README](https://github.com/Azertinv/cipher_fuzzer) describes
composing generic steps and scoring outputs, rather than a concrete
validated decoder. Lymm's wiki still presents group-based families as
conditional candidates. None of those source claims was promoted to a
local cipher fact. This was not a full source-history/current-solution
audit. No external code was executed or message sent.
