# N134: blind progressive recovery capability

Frozen before source generation or native fitting, 2026-11-04.

Hypothesis: c_m[t] = C[(p_m[t]+beta_m+t) mod 83], C an arbitrary
permutation and all p in one arbitrary shared set S, |S| <= 37. All first
symbols are ordinary; time resets to zero per panel. Reversible for a supplied
key. No equal-plaintext alignments, letter assignments, or inherited pins.
Gauge q=C^-1 with q[0]=0 and beta[0]=0; transform planted support accordingly.
This differs from N21's fixed numeric q and N30/N62's contiguous support and
arbitrary shared clock. It is not established as the Noita mechanism.

Question: can a direct Boolean permutation/support model recover complete
fresh keys blindly? Fit 688 prefix cells, minimize |S| with cap37. Use the best
incumbent at the fixed deadline, with no oracle selection. Freeze it before
evaluating all348 suffix codes. Success requires EXACT normalized q, beta,
support, and all suffix codes, not membership or a compatible witness.

Prepare four fresh deterministic synthetic keys, seeds134001..134004, support
sizes26,37,26,37; canonical full panel lengths. Generate iid uniform support
codes except exclude the single code that would repeat the preceding output.
No retries, coverage conditioning, English, or key hints. Truth is retained for
post-fit audit only. The model always allows37, even for size26 positives.
Prepare four global output-renaming conjugacies (seed134100+i); these preserve
every repeat and constitute invariance checks, NOT negative statistical controls.
Every fit uses the same budget. Stop all later fits after either of the first
two originals fails the recovery gate. No actual Eyes fit in this experiment;
any later actual/control study needs a separate frozen protocol, including
matched negative controls and meaningful letter recovery.

Encoding: 83x83 one-hot permutation;83 support bits; each nonfirst-panel base
encoded in seven bits restricted to0..82. Seven conditional cyclic rotations
produce S_m[r]=S[(r-beta_m) mod83]. For every distinct observed (panel,c,t mod83),
X[c,v] implies S_m[(v-t) mod83]. Fixed q[0]=0. No hard band or estimated pin.

Budget: OR-Tools CP-SAT9.15.6755, one worker, seed134,180 native seconds per
fit,240 parent seconds; no conflict/deterministic cap, retries, or tuning.
UNKNOWN means no recovered key, never an exclusion. FEASIBLE is not optimal.
Tiny exhaustive n=5 two-panel oracles and explicit supplied-key serialized-
constraint audits precede full native fits. They must pass or stop before fits.
Zero-native-limit handling is checked separately. Record native status/times,
runtime/code/input/truth hashes and coordinate convention. Audit selected
outputs independently; supplied truth audits are compatibility checks only.

The sole actual corpus is data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Only names/lengths are used to construct these synthetic positives. All actual
data were previously exposed; zero-based header-inclusive half-open prefixes
[0:floor(2*n/3)) and suffixes[cut:n) would be retrospective, not unseen targets.
