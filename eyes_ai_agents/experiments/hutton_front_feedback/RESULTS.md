# Documented front-card feedback: no literal plaintext lead

**No coherent text emerged from the frozen166numeric decoders.** All four
planted messages recover their true constant password and complete plaintext
exactly in the true English/alphabet/framing profile. All eight selected actual
profile outputs are saved in full and were inspected; no fragment is promoted
to a partial solution. This is not an exclusion of Hutton-style ciphers.

The independently motivated rule is present in the cached implementation's
documented default version2:
[GirkovArpa's implementation](https://github.com/GirkovArpa/hutton/blob/master/hutton.js).
Its per-character shift adds the current first alphabet card's original
one-based ordinal to the password ordinal. N255/N258 explicitly tested fixed
shifts without this addition. Their failures were not inherited as a rejection
of the documented feedback rule. Neither this source nor its83generalization
has an established Noita/developer connection.

The exact tested model starts with the numeric order0..82, with no initial
keyword, and uses a constant password ordinal K1..83. Before a step, set
shift=K+deck[0]+1. Decryption finds the observed ciphertext card, reads shift
positions anticlockwise, and swaps the input/output cards. Encryption runs
the corresponding clockwise selection and same swap. Each panel resets.
This is an explicit83generalization of the implementation's26letters; no
foreign code was executed, imported, or permitted to strip ciphertext.

Two complete character lookup alphabets are the N258ASCII32..114 and upstream
BlurHashBase83 alphabets. h0includes all first cells, h1ignores raw0 and starts
the numeric reset at raw1. English/Finnish95printableASCII character4gram
models rank parameters only; saved outputs retain every character, digit,
case and punctuation. Scoring uppercases and treats Base83underscore as space.
No character fitting, alphabet cap, plaintext crib or isomorph input identity
is imposed. Larger/different alphabets are not rejected by this result.

Budget: all83constant passwords x2framings x2alphabets x2language diagnostics,
664prefix scores per dataset. Four plants, actual and the pinned N242context-
preserving control receive the identical3984total prefix scores. The eight
winners per dataset are written to freeze files BEFORE full decoding and
reserve scoring. Selection uses raw[h:floor(2n/3)], with1e-9ties broken by
lowestK. Reserve is348raw cells, decoded with unchanged parameters and
carried state. All target/scorer data were exposed; this is retrospective
validation, not a blind historical holdout or statistical test.

The four known-key plants cross bothalphabets and bothframings. h0usesK1,
h1usesK83; a new fixed pangram-like phrase includes letters,digits,space and
punctuation. Each gets all664scores, and true-profile selection recovers every
cell and correctK. This establishes finite literal parameter recovery only,
not arbitrary keyed-alphabet or long-password recovery. Those cases remain
untested; no keyword, password-length or ordering expansion follows.

Independent check.py uses card-to-position dictionaries rather than list
searches, rebuilds source normalization/Counter4gram probabilities, recomputes
all3984prefix scores, verifies all48selected profile parameter freezes/full
outputs and reserve scores, replays all true-key plant plaintexts, and checks
control histograms/bigrams/split endpoints/repeated4gram invariants and hashes.
One control is no significance distribution or p-value. The mechanical model
has no exact format failure here: incoherent selected text is a failed lead,
not proof every possible intended plaintext is excluded.

Source implementation cached SHA-256:
79a9ed939bf14ee072df6df5d9f75998c72943f1c3a3035d8c75468a05cd2e24.
Corpus SHA-256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Result SHA-256:
bc67f3ef7a6dcb1ec5e90f5fb070ca0e50a9e5795a1cd83be47471e0380bd871.
Exact dependency/plan/model/resource/freeze/selected-key hashes are in
result.json; all dataset-input/plant-plaintext/plant-key/checker hashes are
also in check_receipt.json. Coordinates raw0basedheaderinclusivehalfopen;
all1036solecorpus cells are loaded,1036(h0)/1027(h1)explicit modeledcells.

A preceding five-query web-literature pass for independent83-symbol cipher
designs found no persuasive specific match in its returned results. That is
a bounded search outcome, not a claim none exists. The feedback test above
was justified by the already cached primary implementation, not by a new
creator clue or invented83standard. Cipher/key/plaintext/language remain unknown.
