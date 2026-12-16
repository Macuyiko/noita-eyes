# Complete literal83-character moving-alphabet decoders

Construction attempt, not another alphabet-cap test. N255/N257 leave larger
input alphabets open; user explicitly rejects an assumed26limit. Test fixed
initial card order0..82, decrypt by finding currentciphercardc, output the
cardKpositions anticlockwise, then swap the two cards. Reset perpanel. All
K1..82; h0ordinaryfirst andh1externalmetadata/bodyreset. No keyword search,
hidden initial shuffle, language-fitted symbol mapping, cap, variable shift
or front-card feedback. The arbitrary-key moving-alphabet family stays open.

Two complete displayed input alphabets, each83unique characters:
A: chr(32)..chr(114), the existing ASCII+32 DISPLAY convention used as an
explicit plaintext hypothesis here (not an established encoding).
B: upstream BlurHash Base83 digit alphabet
0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz#$%*+,-.:;=?@[]^_{|}~
used as a character lookup only, not the already failed ordinary BlurHash image
format. Fetch exact helper at previously inspected commit
712a47f946b98c30097eb1ada086ea00b18681ec, read inertly/noexecution. B's underscore
is scored as space; output remains literal. Case folded ONLY for language
ranking; all full actual outputs retain every character/case/punctuation.

Rank K separately for each(h,alphabet,language). EN/FI diagnostic models use
the same retained N06 resource books, Gutenberg body only, NFC, uppercase,
Ä->A/Ö->O/Å->A, whitespace runs collapsed and nonprintable/nonASCII deleted.
First70percent trains sparse character4gram add0.1model on95printableASCII
symbols. Score every contiguous4gram INCLUDINGdigits/punctuation/spaces;
no deleting awkward ciphertext to manufacture words. Selected maxprefixscore,
within1e-9tie lowestK. Language is a competing scoring hypothesis, not a finding.

Budget ALL82K x2framings x2alphabets x2languages=656prefixscores PERdataset.
Actual/N242copy-bigramcontrol/4plants receive identical complete procedure.
No p-value or score-only plaintext claim. Record all scores and winners.
Freeze eight selected parameter profiles BEFORE decoding/scoring their complete
outputs/reserve. Physic state carries across cutoff; no reset at reserve.

Before actual:4supplied literal-family plants cover2alphabets x2framings,
K17(h0)/59(h1),seed258001. Plaintext synthetic pangram plus digits/space/. : ?
has a larger input alphabet, not a26letter fixture. Same9lengths and full656
searchbudget. In its TRUEalphabet/framing, English prefixselection must recover
trueK and all348reserve characters exactly. Other profiles/language diagnostic
only. No hidden-key-generalization/recovery claim beyond this finite family.

Sole full1036data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Trainraw[h:floor2n/3),688h0/679h1; reservefull[cut:n),348cells. Coordinates
raw0based/headerinclusive/halfopen; h1bodyb=rawp-1. All target/resources already
exposed, retrospective freeze not blind holdout. A failed language ranking
or incoherent selected output is NOT an exact family/language exclusion.
Do not add alphabet layouts/keys/scoring variants after outcome.

Independent checker replays every prefix by card-position dictionaries rather
than producer list searches, recomputes model/source normalization and scores
with weighted Countergrams, validates selection/freeze/fulloutputs/statecarry,
plants/control equality ofbudget and current input/key/code/plan hashes.
