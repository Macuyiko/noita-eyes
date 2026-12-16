# N33 — audit the published positional-Kappa inference

## Question and scope, frozen before implementation/evaluation

The public `Noita Eye Glyphs: Analytical Overview` (codewarrior0), section
`Kappa Test (Positional)`, reports pairwise same-index equality after cuts0,25,50:
338/3887,76/2987,31/2087. It interprets the late rate as weak evidence against
alphabets shared by position, comparing English66/1000with random1/83.
The Wiki summarizes this as different alphabets likely used across messages.
These are public interpretations, not established ciphertext mechanisms.

Audit that inference, not N32's failed gate. No Noita key fitting, phase fit,
language fit, plaintext crib or decryption claim. Broad shared-position
HOMOPHONIC alphabets need not preserve character coincidence: with plaintext
probabilities p_a and m_a uniform variants, expanded-code collision is
sum(p_a^2/m_a). N29 already verifies this population identity on an exact toy;
do not present it as a new theorem. N33 adds real-resource calibration of the
published statistic, exact integer allocation, and structure-preserving
conditional controls. It does NOT enlarge N30/N32's cap30and refit Noita.

## Models and falsifier

Shared-clock models: raw output q^-1((h-K[i])mod83), arbitrary shared permutation
q and shared synchronous K, including every first cell. In one mode h is the
ordinary27letter/space index (one code per character). In a second mode83codes
are partitioned among the same27characters and h is selected uniformly among
the character's codes. These are known synthetic mechanisms, not Noita priors.

Feedback comparison: h in1..82, partitioned into82homophones for27characters;
q(c[i])=(q(c[i-1])+h[i])mod83, reset previous position0. It guarantees no doubles.
Shared-clock outputs also have no doubles: independently draw all expanded
codes first, then at each position choose uniformly among shared phases that
avoid the at-most9previous-output conflicts. Every code matrix admits >=74phases,
so this conditioning NEVERselects/changes plaintext or expanded codes. This is
a conditional synthetic carrier, NOTa key-generation/authorship claim. The
same-index equality is algebraically identical for ANY shared phases, including
an independently sampled unconditioned schedule; no-double conditioning cannot
create the homophonic coincidence reduction.

Test the published66versus12 nearest-rate decision rule, threshold39/1000,
at the source's fixed late cut50. Falsifier for its general discriminating
interpretation: mechanically verified shared-clock homophonic English plants
are classified nonpositional despite exact common q/K. Require at least7/8
injective clock plants classified positional as sensitivity calibration; report
all outcomes even if that check fails, never tune threshold or passages.
Feedback plants are comparisons, not a complete null of feedback ciphers.
No frequency/likelihood over unknown Noita plaintexts is inferred from these
specified examples. Failure to reject a clock remains UNKNOWN, not identified.

## Resources, allocation, evaluation and budget

Use ONLY existing N06 English source Gutenberg1661, cached SHA256
922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0.
English+space normalization exactly N06; normalized SHA256
e32fd5fc3bcae562c61d25041b7c89e6e2e71aab7b9e349ce178393a027a4f23.
First70percent (376126characters) supply exact unigram fractions, not a language
optimizer. Allocate one code per character, then each extra code to the largest
exact reduction p_a^2/(m_a*(m_a+1)), ties smallest character index. Separable
decreasing gains give the exact integer minimum for83or82codes. Verify against
64tiny complete composition oracles and an independent dynamic program for
the real27character allocation. No selection using Noita counts.

Eight fixed disjoint calibration passages: normalized offset376126+5000+7000*i,
length1036, split sequentially into canonical lengths99,103,118,102,137,124,119,
120,114. Preflight resource lengths before generating24full plants (3modes x8).
No passage/key/seed replacement or full-alphabet resampling. Report any missing
raw labels. Keys are supplied only for independently checked replay/decoding;
this is not unknown-key recovery. Record plaintext/expanded-code/raw/key hashes.

Sole Noita analysis input data/corpus.json, all1036cells unchanged. Coordinates
zero-based/header-inclusive/half-open. Reproduce all3published counts exactly.
The complete corpus and those results were already exposed: retrospective,
not blind discovery. No fitted evaluation split; cut50is fixed by the source.
All panel-pair comparisons and overlapping tails are dependent, not independent
replications. Report counts by column/panel pair and fixed-versus-free mask.

## Conditional controls

2048panel-local bijective label permutations. Fix every raw label occurring in
a panel's N15known-context mask (existing534pinned cells). Permute other labels
only within identical per-panel histogram triples [0:25),[25:50),[50:end).
Thus preserve all within-panel equality patterns/no doubles, exact labeled
histograms for each tested tail, every known literal/isomorph context value,
lengths/alphabet, and all overlaps within panels. Independently relabel panels
to test sensitivity to residual CROSS-panel alphabet sharing, not destroy
repeated within-panel structures that could explain the signal.

Require changed cells, non-global-renaming equivalence and nonconstant late
Kappa among draws. If any fails, report UNKNOWN_CONTROL_DEGENERACY; no new mask,
buckets/null or extra draws to rescue it. Conditional distribution percentiles
are descriptive sensitivity, NOTdiscovery p-values or cipher probabilities.
Global renamings are invariance checks, not the statistical null.

Seed2026102833. Plant seeds base+1000*mode_index+i; qsample first, then expanded
code choices in canonical panel order, then phases. Independent common-phase
schedule diagnostic uses separate base+100000+1000*mode_index+i RNG. Controls
use one PythonRandom(base+200000)stream, canonical panel/bucket/label ordering.
16global invariance checks use base+300000+i. No optimization/restraints fitted
to target, no hidden hyperparameter/restart budget. Maximum24full plants,
2048controls,16invariance checks,64tiny count/identity and64allocation oracles.

## Evidence and stop

Source is the existing pinned N15analytical_overview.txt (SHA256
8ba36129b1b17449c1c41c0ee3dc8ed06a1cca2c06793c4ade679b75fb7c1b36).
Retrieve only the relevant positional section, not the old research log.
Independent checker imports no runner/generator/allocator: regenerate controls,
check source/resource hashes, verify all keys/roundtrips with physical wheel
tables, count same-index equality by column histograms, verify allocation by
DP and small exhaustive oracles, and audit every classification/limitation.
Preserve outputs, append ledger and run python -B verify.py. Full solving still
requires evidenced mechanism/key/meaningful9panels and independently distinguishing
solution replay; this inference audit is not any of those deliverables.
