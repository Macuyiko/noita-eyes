# N84 — exact static-token factorization separates banks from initial order

**Mechanics prerequisite, not a recovered key or plaintext.** Given a proposed
initial center H, the ciphertext determines a unique reserve-token stream
without knowing initial order, insertion depth or bank assignment. A repeated
token's distance depends only on a bank-color count. All finite checks and a
separate inverse-ownership audit pass. No unknown-key/native/letter fit occurs.

This work runs while N83's actual source-policy search remains unchanged.
It supplies a route to separating that large coupled search; it does not
alter the live model, source policy, masks, parameters or selection rule.

## Conditional identity

Initially each noncenter card owns the token named by that card. When raw c is
selected, its token transfers to the old center; c becomes center. This transfer
can be reconstructed from raw cards plus H alone. Selecting the current center
is identity, emits a Noneevent and leaves token ownership untouched. Every panel
resets. H itself has NOTbeen inferred.

Within either side of the insertion point, selected token b moves to the front
of its own bank. It never changes bank. For its repeated occurrence, let D be
the distinct intervening non-Nonetokens. Its bank distance is exactly

```text
1 + number of tokens in D that share b's bank.
```

For first occurrences, initial distance plus the number of previously selected
same-bank tokens initially behind b gives its distance. Left/right bank slots
are k-r/k+r; Noneis slotk. `THEOREM.md` proves the transfer/move-to-front
induction and converse. Unknown bank bits remain unknown; first-occurrence
positions, H, active selectors and meaningful text are still required.

Unlike N49's DIFFERENTfixed-reserve-permutation model, updates here depend on
the selected token. Its `F^t(b)`law must NOTbe imported. The new colored-reuse
formula removes initial-order variables only from repeated-token events. A
low-diversity bank coloring would be a necessary subset, not a complete key.

## Exact validation and limits

| Fixed check | Result |
|---|---:|
| Degree4all24orders x4depths x1024length5raw rows | 98,304key-streams |
| Corresponding physical cells | 491,520 |
| Identity/Noneevents, including adjacent raw repeats | 122,880 |
| FixedH/raw-stream cohorts with order-independent token trace | 4,096 |
| N79supplied full-size keys physically replayed | 8keys/8,288cells |
| Full-size global raw/key conjugations | 16/16,576cells |
| Actual damaged token traces rejected through validator | 2 |
| Unknown-key/native/actual-corpus fits | 0 |

All three descriptions—literal card motion, token-bank move-to-front and rank
counts—agree. The full-size keys are SUPPLIEDexisting synthetic truth, not
blind recovery. Their original N79recovery/coverage failures stay unchanged.
All conjugations preserve counts/copies/overlaps/equality structure; they are
invariance checks, not statistical alternatives or independent confirmations.

The independent checker imports no producer/token engine. It replaces forward
card-to-token ownership with inverse token-to-card ownership, card lists with
inverse physical positions, and timestamp bitmask construction with literal
history slices/sets. It checks every finite case, all saved events/masks/ranks,
source/key/raw/permutation hashes, counts and scope. A real event changed to
the forbidden center-token label or a false Noneis rejected by the trace
validator. This is same-agent separate code, not independent human review.

No optimizer, native solve, timing search, source replacement, new HTTP, old
executable framework, foreign source execution, core edit, commit or push.
Canonical data/corpus.json is integrity-loaded only and remains the sole actual
analysis corpus, full1,036cells, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Synthetic cases never replace it. Time positions zero-based/header-inclusive/
half-open when tied to a corpus view; token IDs and side distances are separate
mechanical coordinates. All actual target data had previously been exposed.

## Binding and use

- Index SHA256: `ae4edf050bb216e9964ca960a868b9e99c7c67dae1eed5df4dd08113179e0f99`.
- Details gzip SHA256: `87fea6cf3f0bd26e5b87d3570e7343219c342df0e9a1e33be8c9eac97783e3dc`.
- Checker SHA256: `ea879fea2b1231c333a3c9f78b047eb97704267b0330e81c940a4944edc528ab`.
- Index records exact protocol/theorem/producer/engine and supplied-source hashes.

```text
uv run --no-project python -X utf8 -B experiments/bank_tokens/run.py
uv run --no-project python -X utf8 -B experiments/bank_tokens/check.py
```

Original writers refuse overwrites. This factorization reduces a possible
conditional bank search to at most82color bits before initial ordering. It
does not prove identifiability, fast recovery, a smaller total key, statistical
support for the mechanism, a historical key, language or meaning. A future
bank/order recovery algorithm needs its own frozen budget and known-positive
calibration. The actual full solving goal remains active and unfinished.
