# Fixed-slot reinsertion with affine ciphertext ranks

The search uniquely recovers both planted outer keys and all **466**
reserved latent codes. It also finds a high training score on the
Eyes with raw 0 included. That score largely disappears when the
openings are excluded from scoring. The best guarded Eyes candidate
transfers within the range of the matched controls.

## The outer codec

Each panel resets an 83-card deck. Map the raw eye x to position
(ax+b) mod 83, read the card there, remove it and reinsert it at the
same fixed slot k every time. At any state a card has one read position,
so the encoder can emit that position. The starting names of the cards
are absorbed into the inner codebook. Reflecting the deck replaces
(a,b,k) by (−a,82−b,82−k), and complements every latent identity, leaving
equality and bigram counts unchanged. The scan covers all 282,449
reflection representatives in each framing. It extends the positional
endpoint experiments to all interior slots and affine rank maps.

The first seven panels select the best 32 settings by repeated ordered
bigram pairs, skipping doubles in the decoded codes and counting
identical raw prefix-tree transitions once. Ties use ascending k,a,b.
The reserve score on W4/E5 is the sum of products of train and reserve
counts for each retained bigram. This selects outer keys only, with no
known plaintext, alphabet cap on observed codes, or isomorph equalities.

## Calibration and test

The two physical fixtures use distinct fixed 83-card homophone
charts, two nonoverlapping prose passages, and known distinct affine
outer keys with interior destinations. Their encoder chooses among
valid homophones without repeating the preceding raw symbol. This
matches the Eyes' observed absence of adjacent raw doubles. Some of
the 83 available latent codes are unseen in each plant.

| Original scoring | Training collisions | Reserve transfer | Correct reserved plant codes |
|---|---:|---:|---:|
| Plant, retained lengths | 186 | 102 | 234/234 |
| Plant, external lengths | 202 | 121 | 232/232 |
| Eyes, raw 0 retained | 182 | 57 | — |
| Pair-preserving controls, retained lengths | 95, 98 | 32, 22 | — |
| Eyes, raw 0 external | 71 | 27 | — |
| Pair-preserving controls, external lengths | 76, 74 | 30, 22 | — |

The in-sample lift with raw 0 retained prompted a follow-up on all
32 archived N770 controls. Those retain long copied paths and the
E4/W4 anchor in addition to per-panel directed pair counts. Under
the original mask, their winning training scores reach 178 and their
reserve transfer reaches 106. Twenty-seven of 32 have reserve
transfer at least as high as the Eyes' 57.

The guarded run still updates the deck through the first 30 raw
cells, but scores only bigrams whose two positions lie at or after
raw 30. For the previous Eyes winner (53,70,11), the training score
falls from 182 to 32 and reserve transfer from 57 to 13.
Rescanning every setting under the guard gives a different winner
(53,50,11), scoring 52 in training and 17 in reserve. The controls
reach 54 and 22, respectively. Nine have reserve transfer at least
17. The guarded plant still recovers its unique correct key, with
scores 90 and 45. The guarded reserve criterion did not admit a
language fit for the Eyes.

All Eyes data are from the previously examined full corpus.
Coordinates are zero-based, header-inclusive, and half-open. The
guard was defined after the first ranking and has its own plan.
The independent audit uses literal deck reconstruction for every
shortlisted entry, independently repeats eight full rankings, and
verifies the planted forward and reverse replays. Source, data,
binary, log and shortlisted key hashes are archived.

The experiment gives no predictive key for the Eyes under this
statistic. More general position charts, a different reinsert rule,
or a reading with weak bigram transfer could behave differently.
