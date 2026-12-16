# N56 — exact one-panel likelihood validated; shared-key shortcut is invalid

**New analytical result, not a decryption:** unknown first-occurrence ranks can
be integrated exactly for ONEpanel under a uniform initial-deck prior. All64
tiny cases match literal deck/plaintext enumeration, and full-size scaled versus
log-domain checks agree. But multiplying panel marginals is NOT the exact
likelihood for one common reset deck. Exact witnesses put the shared joint both
above and below that product.

For the proposed marginal product, the canonical training data also leave the
arrangement of channel rows[55:83)unidentifiable. No unknown key, letter map,
channel or plaintext was fitted. The full solving objective remains unachieved.

## Why this advances the recovery question

N08/N13failed homophonic move-front recovery. N13marginalized missing characters
inside overlapping quadgrams but did not model the carrier/new-card event. N56
derives a genuinely normalized generative emission, without pretending that a
probability identity or supplied-key roundtrip recovers the historical key.
N39's deterministic<=30rank exclusion does not cover this82rank homophonic model.

For rank-channel C[r,l], pi/Markov A, and Sdistinct cards previously seen:

- A repeat's initial-order-invariant rank k has emission C[k,l].
- A particular new raw label has emission sum_(r>=S)C[r,l]/(n-S).
- C[0,l]=0forbids adjacent repeated raw outputs.

`DERIVATION.md` proves exchangeability, normalization and the shared-key/tail
boundaries. For fixed knownQ/deterministicF, the generative score also contains
the actual uniform-carrier factors1/n_l, not a decoded-text KL substitute. No
new optimizer, repair of N13/N55, or actual mechanism/language claim follows.

## Exact small-model validation

Independent checker uses position-table card updates and explicitly sums all
hidden plaintexts, rather than importing the producer's card lists or forward
recurrence. Exact Fractions retain zeros and all original outcomes.

| Check | Verified work/result |
|---|---|
|64tiny stochastic/deterministic channel fixtures, n3/4/5|3156initial decks and50496hidden-plaintext terms; all128panel marginals agree exactly|
|All length3raw paths at n3and4|91paths, total probability1each distribution;43adjacent-double paths have exact probability0|
|First output|Every raw label has probability1/n|
|Shared-Qversus product in64fixtures|24disagreements;40agreements include zero cases, not evidence of general independence|
|Fixed identical first-card panels|Shared1/6versus product1/9|
|Fixed different first-card panels|Shared1/12versus product1/9|

Thus the product is neither the shared joint nor a general one-sided bound.
It is the model with independently redrawn initial orders. The true N08model
uses one common Q; a later recovery algorithm must preserve that distinction.

The additional FROZENn5tail-swap fixture gives both marginals19/1600and shared
joint57043/320000000BEFORE AND AFTERthe selected swap. The product361/2560000is
unchanged too. This planned candidate did NOT distinguish the shared joint.
It is explicitly a nondistinguishing result; no alternate swap/fixture was
selected afterward to manufacture evidence of shared-tail identification.

Seven audit negatives reject a false tail bound, omitted new-label denominator,
cross-panel joining, false shared-product claim, altered probability, wrong
source hash and nonzero forbidden-rank0channel. These are correctness checks,
not additional unknown-key searches or language recovery gates.

## Full-size SUPPLIED-key/channel validation

Sixteen fresh common-deck streams contain16576physical cells in total. Every
supplied Q/F/carrier rank/plaintext/ciphertext is independently reconstructed and
replayed. Every letter has at least one active rank; the remaining56ranks are
allocated from pinned Holmes unigrams before shuffling. Coverage is not resampled.

The numerical language model is first-order English: pinned Holmes first70percent,
piand smoothedP2, not a claim that the source/puzzle obeys that Markov model.
Cipher plaintexts are known Frankenstein passages, used to validate mechanics
with supplied keys, NEVERprovided as target cribs or recovered texts.

Scaled forward prefix/full probabilities are checked by separate log-domain
forward recurrences. Full-minus-prefix conditional suffix logprobabilities are
model assignments, NOTcharacter accuracy or frozen predictions of plaintext.
No full83!initial-key enumeration or shared-Qlikelihood computation is claimed
at degree83; only the exact individual-panel marginals are evaluated.

Across these16fixtures, M=51..60and the unresolved marginal-product tail contains
23..32rank positions. Swapping channel rowsMand82leaves every training marginal
product unchanged. Fifteen swaps produce genuinely different channels; fixture13
swaps identical homophonic rows and is not counted as a distinct alias. Suffix
logprobabilities can differ, sometimes favoring an alias over the supplied true
channel; those scores do NOTestablish key/plaintext identity. No refit, selection
or suffix-based rescue occurs. Thirty-two transported raw-label/Qconjugations
replay all cells and preserve the recorded marginal probabilities.

## Canonical structural consequence — no target likelihood or fit

All1036canonical cells are loaded from unchanged data/corpus.json. Prefixes are
firstfloor(2n/3)per panel,688cells; suffixes348. Positions are zero-based,
header-inclusive and half-open. Only causal repeat ranks/coverage are computed.

| Panel | Distinct cards in training | Training repeats | Suffix repeats |
|---|---:|---:|---:|
|E1|43|23|19|
|W1|45|23|23|
|E2|49|29|27|
|W2|47|21|20|
|E3|55|36|34|
|W3|51|31|28|
|E4|51|28|29|
|W4|55|25|27|
|E5|52|24|27|

The maximum is M55, so Crows[55:83)(28positions)enter all training single-panel
marginals only through their per-letter sums. This proves row-arrangement
nonidentification for the PRODUCT OF MARGINALS, not the actual shared-Qjoint.
There may be fewer distinct aliases if rows are identical; no actual F/channel
or tail letter counts are inferred. Fourteen suffix repeated-card positions
have causal rank>=55; this is coverage, not fourteen errors/predicted characters.

No target C/F/Q is supplied, fitted or scored; no target likelihood, plaintext,
source matching, optimizer, native solver or key search occurs. All target data
were historically exposed; these are retrospective structural/method deductions.

## Bindings and reproduction

- Sole analysis corpus SHA256:
  `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
- Holmes bytes: `922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0`.
- Holmes normalized: `3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331`.
- pi/P2model: `9a7da4bf4591e02a809b486420682e5a70f94cbc3815f471d3e9d356a9e6713d`.
- Frankenstein bytes: `2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42`.
- Frankenstein normalized: `63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433`.
- Original result: `eb30de0f66955fceb3150bec586d2410e2309b7ccff55881e506d097c03b4e5a`.
- Independent audit: `fa2a980ebd93862985f99eac45a9900fa18ef2b7cabc2ae40a85f9d6a7692fac`.

Exact protocol/code/key/channel/raw/plaintext/rank/model/source hashes and Fraction
values remain in the reports. The new seeded supplied keys are mutually
distinct; source resources/corpus and some text were exposed before. This is
not a blind unknown-key recovery experiment or historical execution authentication.
The checker is separate same-agent code, not independent human review.

```text
uv run --no-project --with numpy==2.5.4 python -B experiments/collapsed_rank/run.py
uv run --no-project --with numpy==2.5.4 python -B experiments/collapsed_rank/check.py
uv run --no-project python -B verify.py
```

Original writers refuse overwrite. The original producer's audit-pending
status remains byte-preserved; the separate completed audit supplies verification.

After the reviewed N56ledger addition and ledger-only manifest update,
`verify.py` passes14tests,24hash-pinned files and70scoped ledger entries. This
checks baseline consistency, not a historical mechanism/key or decryption.

## Full-goal audit — still unfinished

| Required outcome | Current evidence |
|---|---|
| Actual complete mechanism/key | Not recovered. A one-panel marginal and its limits are validated, not an unknown full key. |
| Meaningful complete nine-panel plaintext/language | Not established; no target character fitting or decoding. |
| Independent distinguishing solution validation | Not achieved. Probability identities, known keys and symmetries are not a historical solution. |

The next recovery design must account for the common initial deck and avoid
claiming individual tail entries identified by the independent-panel product.
N08/N13/N39and all original failed tests remain unchanged; the full goal stays
active with no overall research blocker.
