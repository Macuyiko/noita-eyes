# N172: external-first-symbol English bag search yields no plaintext lead

Treating each initial symbol as unmodelled metadata does not produce a coherent
actual decoded text in this run. The selected map beats16/16new matched controls
on training language score and11/16on suffix, but all nine complete body strings
are incoherent. Some frozen bag-phase domains are empty on the full body, so
this selected map cannot be its full83label bag encoder. That is not an exclusion
of the general family, metadata interpretation, English or other mechanisms.

This was frozen separately from N171ordinary-first. No N171key/result is changed
or relabelled. The observed common full[1:3] opening motivates testing a distinct
first-cell policy; it establishes neither a header function nor any plaintext.
The model is one shared83->26English-letter map, shuffled homophone bags,
arbitrary initial partial rounds per panel/pool, and NOcipher action for the
external first symbol. A header driving cipher state remains outside this test.

The source corpus remains all1036symbols. Body1027, search EXACT full
[1:floor(2*n/3))679, original suffix348. The split is NOT recalculated after
omitting ninefirst cells. Default coordinates are zero-based/header-inclusive/
half-open; internal bodyb=fullpos-1. Independent literal full-position filters,
wrong-cut negative and nine header-only mutation checks agree. Synthetic raw
arrays remain full-length; their plaintext arrays are explicitly body-only.

Fresh reserved final20% generic Gutenberg1661body passages at36000/37500,
1027characters each, are encrypted under new keys172001/172002. Each panel
gets an independent raw metadata value before its body. The same26letter
frequency-based83homophone allocation and arbitrary partial/permutation-refill
construction are used, with no no-double/coverage conditioning or retries.
Global renamings172101/172102are invariances, not independent sources.

| Calibration | Body-prefix correct /679 | Suffix correct /348 | Exact map entries /83 |
|---|---:|---:|---:|
| plant0_original | 678 | 346 | 80 |
| plant0_conjugate | 678 | 346 | 80 |
| plant1_original | 678 | 348 | 79 |
| plant1_conjugate | 678 | 348 | 79 |

All four pass the frozen90%character thresholds, with both members of each pair
fitted/frozen BEFOREeither truth/suffix comparison. This limited success on two
passages from one previously used book is not general or exact key recovery.
Selected scores exceed true-map scores by4.239/5.100nats; rare-letter errors
remain. All four frozen synthetic encoder maps fail full bag compatibility,
despite high character accuracy. No exact encoder-state recovery is claimed.

N170/N171engine ANDworker bytes are unchanged. LM is the cached N06English-letter
Markov3minusmonogramKL trained on first70%; the monogram table uses679mass as
required by this input. Same prefix-derived cap26partition initializer,
8restarts x250000attempts, seeds170700+r/170900+r,60%reassignment/20%glyphswap/
20%wholepoolswap, hard bag validity, full LM scoring,15->0.5temperature and
best TRAINscore/earliest-restart selection. All21fits/168restarts/42million
attempts complete, no timeout, retry, extra seed or suffix-selected map.

The16controls are NEW N44-style per-panel bijections, not the old N44hashes.
They additionally fix every raw header value, preserving literal initial
symbols, full ANDbody-prefix per-label histograms, suffix histograms, pinned
contexts, within-panel equality patterns and no doubles. Every permutation,
RNG seed and invariant is independently regenerated; each differs globally.
Changes range174..204cells. Identical fitting budgets apply to all17actual/
control cases. Control ranks are descriptive, not pvalues or meaning evidence.
The selected actual score is-2359.562506682676prefix and-1468.871483913559suffix.
No causal comparison to N171scores/ranks is made: counts and controls differ.

All17actual/control selected maps have empty full phase domains. For each F,
all prefix-admissible phases were frozen as a domain and filtered by suffix
observations without choosing a new phase/F. Actual legacy smallest-prefix
point choice has126duplicate violations, but the stronger selected-map failure
is emptiness even after allowing ALLprefix-admissible phases. This rules out
only that frozen map under the declared83label bag model, not all possible keys.
No full-data refit, new alphabet/header variation or guessed prose followed.

Independent main audit verifies504saved initial/best/final key states, scores,
selection/counters, prefix-only NPZ layout, known-source RNG/physical2054body
draws, initial partition witnesses, controls, all input/model/key/code/runtime
hashes,1024mechanics fixtures and ALL256new trace steps. Trace attempts146/64/46,
outcomes21noops/101hard rejects/85Metropolis rejects/49acceptances. Three damaged
fit artifacts are rejected. Not all42million compiled attempts are replayed.
The producer/main audit share an occurrence-index phase-report helper; a
separate independent literal-block segmentation audit verifies all21body phase
domains and original-full-coordinate suffix failures, rejecting3domain damages.

All nine actual body outputs were manually read and retained in TARGET_OUTPUT.txt,
with raw initial values separately labelled unmodelled metadata. This manual
incoherence assessment is not a mathematical impossibility result. All actual
data were already exposed, so suffix evaluation is retrospective. No historical
key, plaintext, language/mechanism or solution is established. No HTTP, foreign
code, game execution or creator contact occurred. Core code/data unchanged;
ledger registration and baselineverify complete the bounded record.

An untested stateful fixed-pivot swap idea is separately described in
NEXT_MODEL_NOTE.md; it is not evidence or part of this experiment. It needs a
new protocol, mechanics/recovery checks and suitable state-preserving controls.

| Artifact | SHA256 |
|---|---|
| PROTOCOL.md | 189c36497c9944781ffe317f87bd3c2f2a2bb78671342615da52f92e7c181b54 |
| engine.py | 4235481daaa9e0d71e92d92f1d18bc4853687eed29601377422518967664ad6e |
| worker.py | aefcc2236f145f426f10ace5061fb742f99f6de756c7fd0ff8cabd36a450c523 |
| prepare.py | 044fd2b6798a14276b4d7186d5c352968ebc5679c60c4e0d94e69c30a2dddebe |
| run.py | a0ac417465f532198bda3e1b19e75b2b8d77c85981f785fbdc82c33d7d00b739 |
| inputs.json | 7e64ee36358f06ad39cf8ab0eb2b1a8a97098f7e9b546163d792d040a90b03ce |
| model.npz | f5ed25347460a923a733dfc2d868d0a426488893a5bacc7f04736c55ae6a0608 |
| trace.npz | a2b28fa809613a85c3b07cb628e5f038bb00f89af2cdbaae6d65b32436a170e6 |
| preflight_audit.json | e8afaac87e2afe666d75f21153fda7b63a99a863c5fb4192edcc1416e88d744f |
| report.json | 5adfbba2c95279f78d3a85d600325988cfc71f91466efdf1dd2cc23dd815cd62 |
| check.py | 2c3ea4f99cb71a35c07cbaa2fe618daf3f0a02d0a5c337c3aa07916deb9b83b2 |
| audit.json | 6552eebe473e3992b2b7b8688d1ee77199cceb57d55793903527e5989f074171 |
| phase_audit.py | c601aa3417b24b6f37ae9d3d35cb9938630e21c6fea2815c367209176da6f227 |
| phase_audit.json | 36c1b83242c9caf1f4680dcc1c78b7e79fd26b2e856fe160acb808278cfa26e7 |
| review.py | c8137eab41bfe99a050d68d09cc01472cc632dbf9ff371840957f56f8a3588f9 |
| review.json | b5fb726fdd9abd678cb2684125c1da8b550710aeba05e568187f86cfed26bd8c |
| NEXT_MODEL_NOTE.md | 864ae8e9915c99eb1f06aa2e8000d8f06c4584f13267e3ed067646730f2af050 |
| TARGET_OUTPUT.txt | 638239bd62540a50edaebd1a52530a2b71bdb02b5bdb6c4584927c8dca97112d |
| data/corpus.json | 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276 |
