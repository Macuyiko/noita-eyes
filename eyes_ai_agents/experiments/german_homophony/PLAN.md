# One German direct homophonic recovery pass

Frozen before acquisition/model fits. No German source/language has been
established. This tests one gap in N06/N18/N292, which covered EN/FI/Latin.
Model: single shared static raw symbol->German character map, homophones
allowed, raw0 explicitly external metadata, no transforms, no crib/source
offset fitting. Plain alphabet abcdefghijklmnopqrstuvwxyzäöüß0123456789(space),
41 characters. NFC then lowercase; other characters become spaces, collapse.
No case/header/order/alphabet variants after evaluation.

Resource: official PG77905 Deutsche Märchen gesammelt durch die Brüder Grimm,
German text (1921 edition; electronic release2026), chosen before fitting.
Use as language statistics, NOT a hypothesized exact plaintext or historic
artifact. Earlier PG20050 pointer turned out to be audiobook, not acquired;
PG5314 is English. No acquisition after an outcome to change the model.
One official plaintext download; retain byte hash/URL/response metadata.
Use entire START..END body including internal front matter; first70% trains
unchanged N06 smoothed4gram+monogram objective; last20% supplies calibration.

Same N06 annealer:8 starts x250000 proposals per fit,600s guard between starts,
highest prefix score selects. Seeds334100+10*i for two plants;334500actual,
334600control. Save all restart maps/scores and selected key-only freeze before
decoding reserve. No source/seed replacement, resampling, extra budget or fits.
Prefix raw[1:floor(2*n/3)]679, reserve348, body1027; all1036 corpus loaded.
All actual data previously exposed; retrospective, not blind prediction.

Two fresh static-map known-prose plants BEFORE target, keys/carriers seeds
334001+i; source reserve offsets floor(reserve_len/3),floor(2*reserve_len/3),
consecutive nine lengths. Allocate83 homophones proportionally, >=2 for any
character doubled in supplied text; uniformly choose except prior raw label.
Arbitrary raw0. No coverage/source filtering. Both must recover>=90% reserve
characters; failure means method UNKNOWN, actual/control UNRUN.

If admitted, actual and ONE unchanged N242 copy/bigram/split preserving control
get identical fit budget. One control is no p-value or independent replications.
Accept a lead only from coherent full texts plus frozen reserve performance;
scores/fragments alone do not identify plaintext. Heuristic failure never
excludes German, homophony or other ciphers. No broader language sweep.

Independent scalar Counter scores/conditional ngram probabilities, source
normalization and key/carrier regeneration, every restart/selection/freeze/
full output/accuracy/input-code-model-key hashes. Shared annealer is pinned,
not reimplemented trajectory-by-trajectory. Raw coordinates zero-based,
header-inclusive, half-open; body index b=raw b+1.
