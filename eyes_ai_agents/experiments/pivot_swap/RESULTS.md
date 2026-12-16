# N173: fixed-pivot swap reduction verified; no complete plaintext recovered

The hypothesized variable-pivot swap cipher reduces exactly to a stateful
carrier transform followed by one83->26letter map. Unknown initial deck order
is absorbed into that map under this precise pivot/absolute-slot rule. The
reduction is verified by induction and independent physical-deck checks. This
is a model-conditional deduction, not an observation about Noita's mechanism.

Fresh character-recovery tests pass. The actual frozen map yields wordlike
fragments but no nine coherent English body messages. It beats all16joint
controls on training language score, only8/16on suffix. The ordinary fixed-top/
first-IV-swap model is distinct and was NOT fitted in this experiment.

Model: a displayed first raw card h identifies pivot position C^-1(h) in one
shared arbitrary initial deck C. Each body output selects a nonpivot physical
slot r, emits its card and permanently swaps it with the pivot. A homophonic
slot map H(r) gives the letter. This mechanically forbids adjacent outputs
being equal, including header->firstbody, but MANYother models can do so too.
No authoring hint, language, homophones, plaintext alignment or crib is assumed.

For each card c, track its current slot's INITIALcard label R(c). Initially
R(c)=c. For next output c, carrier x=R(c), update R(head)=x,R(c)=h,head=c.
Then F(x)=H(C^-1(x)) is the decoded letter. SEMANTICS.md proves the invariant,
inverse and relabelling covariance for arbitrary size/order. The canonical key
description is83*log2(26)bits plus complete algorithm/header/language/resource/
selection specification. Physical C is a gauge, NOTa recovered83!parameter.
Homophonic carrier choices remain encoder randomness. Any nonrepeat stream has
some compatible carrier sequence; re-encoding alone never establishes meaning.

Mechanics: ALL161668 n2..5deck-permutation/pivot/length4selector cases,
646672bodycells, plus forbidden pivot/output negatives. The producer's complete
tiny decoded/re-encoded output is bound by a rolling receipt. The independent
auditor reconstructs every record with actual physical tuple/list decks rather
than importing codec/producer; its hash matches exactly. Preparatory/receipt/
auditor executions repeat this SAMEfinite universe, not independent samples.
Sixteen fresh83card known-key original/global/per-panel covariance fixtures
check49296bodycells across those three related views; these are mechanics,
not blind key recovery or statistical negative controls.

Fresh source bodies come from cached N06Gutenberg1661en_letters final20%offsets
42000/43500,1027characters each, keys173001/173002. Each letter has>=2of83carrier
labels in the SOURCEdesign; remaining labels are frequency-weighted. Physical
C is independently shuffled, H derived, header h chosen, and selectors drawn
uniformly from the letter's carriers except h. No carrier retries, coverage or
no-double conditioning. Source construction automatically prevents doubles.
No total-encoder/min2constraint is imposed on fitted F. Globalrelabellings use
173101/173102and are equivalences, not two more independent passages.

| Source | Training correct /679 | Suffix correct /348 | Map entries /83 | Prefix/full carrier coverage |
|---|---:|---:|---:|---|
| plant0_original | 676 | 345 | 75 | 77/80 |
| plant0_conjugate | 676 | 346 | 76 | 77/80 |
| plant1_original | 676 | 347 | 76 | 78/79 |
| plant1_conjugate | 676 | 347 | 76 | 78/79 |

Both members of each pair were fitted/frozen before either truth or suffix
comparison. Allfour exceed90%character thresholds, permitting target fitting.
This is limited prediction ability on two passages from one previously used
book, not general/exact key recovery. Unknown carrier labels and rare errors
remain. Selected training LM scores beat truth by12.759/5.008nats; higher LM
score is not synonymous with a correct key, even in these known-source tests.

Inference: N06cached English-letter Markov3-minus-monogramKL, trained first70%,
679mass table, unigram-weighted starts,8restarts x250000attempts,60%reassign/
20%glyphswap/20%wholeletter-class swap,15->0.5temperature, full LM per non-noop
trial, strict best TRAINscore/earliest restart. No bag constraints. The initial
head is specified by h in this model; no83alternative common heads were searched.
All21fits/168restarts/42million attempts complete; no timeout/retry/extra seed,
language/header variant, suffix-based reselection or full-data refit occurred.

All16joint controls are distinct, non-global and admitted by the frozen rule.
They change116..143raw cells and preserve raw full/body prefix and suffix
per-label histograms ANDderived-carrier prefix/suffix histograms, literal raw
ANDcarrier pinned contexts, local headers, within-panel equality/history and
no doubles. Per-panel codec covariance and all RNG permutations are verified
independently. No looser fallback was needed. Same inference/selection budgets
apply to all17actual/control fits; score ranks are descriptive, not pvalues or
independent replication from overlapping windows.

The selected actual decoder has training score-1716.554910820043 and suffix
score-1399.4013567799484; all83carrier labels occur in its fitted prefix and full
body. All nine complete outputs were inspected (MANUAL_REVIEW.md). Fragments
were not promoted to cribs/letters or edited into a proposed reading. The
wordlike output, median control suffix rank and mechanical replay do not
establish meaningful plaintext or this cipher. A heuristic miss remains
possible; no cipher/English/header family exclusion is claimed.

Independent audit imports no codec, engine, worker or producer. Besides the
complete physical mechanics receipt, it checks source RNG/2054physical source
body draws, scalar Counter LM/model/sanity, all504saved initial/best/final
states and scores/selection/counters, full-history prefix/suffix continuity,
prefix-only NPZ arrays, joint controls, key/input/code/runtime hashes, ALL256
new proposal trace steps and3damaged fitted artifacts. Trace kinds163/51/42,
outcomes9noops/169Metropolis rejects/78acceptances. It does NOT replay all42m
compiled proposals or prove global optimization. A nonidentity physical deck
independently reproduces every source/actual/control carrier stream; this checks
the gauge/codec, not plaintext or a recovered physical initial ordering.

All1036actual raw symbols remain in sole data/corpus.json. First symbols are
used as model state, not thrown away. Search is original-full[1:floor(2*n/3))
679carrier cells; original348suffix cells are never worker fitting inputs.
State is NOTreset at suffix boundary. Wholebody1027, bodyb=fullpos-1; all
coordinates default zero-based/header-inclusive/half-open. All actual data
were previously exposed, so evaluation is retrospective. No corpus fixture
substitution, HTTP, game/foreign-code execution or external contact occurred.

NEXT_FIXED_TOP_NOTE.md contains a separate UNTESTEDconditional reduction for an
ordinary fixed top and first IV swap: a common initial head u remains unknown.
No selected u, new fit, inferred letter value or plaintext is supplied there.
It needs new mechanics and fresh unknown-key calibration; N173stays unchanged.
No historical mechanism/key, language, complete meaning or solution is claimed.

| Artifact | SHA256 |
|---|---|
| PROTOCOL.md | 85d9f7bf2616c1e4d1c56db6d5a366fd40af1bc6f3b24ab21f0635b9057a2cb3 |
| SEMANTICS.md | c6240a3e761e2d25fabc4327571305afb9264c0bb569ee62d57f01d6cea9f7ee |
| codec.py | 0f63242b7f61b123b09231f9453b606bf9ae79d913b7ca8c316e97c9c0bde7a1 |
| engine.py | 075be361f5ff88831e89533b8b394114e6892baa98ac930be3bf2b0842ab8ff7 |
| worker.py | b7a48cb08e571fe1db7802a521db841aaac57adffdd9999166f93966b0dfc06d |
| prepare.py | 52c615d085075a9d7b5ec6e329936fa0b9d1734d1fdf6c6f1db7bc36bbbe771e |
| mechanics_receipt.py | edf93749378126c4190832abcf9d7c66a66ca0ee4d3ecf9728a9a06638538619 |
| mechanics_receipt.json | 45aeaee16f524a1a8fa0bedbef51e6298480cc02b7b8c23033f571df8b5e3eac |
| run.py | 20033b6ca4c2dd04e41bae97330dd43a50a4b90b55f3bc07ad752edb86a9722f |
| inputs.json | 9a410e575bbd6fb91f9fa359cf66e3761ef3c12b895bcf807c9b6f0055931cd2 |
| model.npz | f5ed25347460a923a733dfc2d868d0a426488893a5bacc7f04736c55ae6a0608 |
| trace.npz | c2afcc78d432713378ab16fce2cdf594d8acf6e489f6cb285b8f05d98076701c |
| preflight_audit.json | 2e8bb226610bbb99a4be376faf692dbdcb2dbcf3e58223ca562426751d19091f |
| report.json | a72c921ba80d978a1fe0fe0e97b1d702e9161d62595ca5724b271538ff65b04c |
| check.py | 7f06f188a6b59df37ee8cd347671aace7f28c7270b67b902fe60a00a0685a709 |
| audit.json | a6e59e019fd092e2a6298d6d45418f79842660e67998e9fd0033602dc9d4829c |
| review.py | 8b7cdc6a7965dd3d77fbd8b0cf69a8608ee9c68462acec9f720b31999faa74fb |
| review.json | 51ffe466de2e2a7b09a2ff33b517c0a00c24eb71f8ac7a787dd165ce3e86cbe8 |
| MANUAL_REVIEW.md | 8b2fab311e58d8b94a5a09d625a8392bbb41e0c9478cc8a3678a6c6a7c82bb0d |
| NEXT_FIXED_TOP_NOTE.md | 161a2fe8851cdefb8680722eca093f45cded215f9c57b6e68c4e4a6df03739f1 |
| TARGET_OUTPUT.txt | bca3a1fbd4c1fab41d291b939ffcd08339baf44019d2f970c7d429b3421910b5 |
| data/corpus.json | 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276 |
