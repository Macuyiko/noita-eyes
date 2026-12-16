# Forced common opening before wraparound

N895 proves a MODEL-CONDITIONAL opening result for the original fixed-window
Naugam emit/swap/right-rotate rule, common root before distinct ordinary first
inputs. Require integer K<=D+S<=n-K, S>0, WITHOUT wrapping D+S. Set

    L = floor((n-D-K)/S).

Whenever ciphertext openings agree after raw0, all their input heads agree
in raw[1:L+1), up to their common prefix's end. No header-label exclusion is
needed. With D>0 no label touched by either initial swap can appear in that
shared interval. Proof: a changed card's upper position cannot be read or
passively captured before wraparound. Untouched cards stay at equal positions
under the common earlier updates. Full proof and boundaries in THEOREM.md.

Both frozen claims pass: original prefix-avoids-headers version and the
separately declared stronger version. Finite complete continuation checks:
560 parameter/first-head-pair configurations n5/7/9/11,
4475 canonical prefixes through EVERY full safe
horizon, including111 repeated-label cases.
Header labels were never filtered out of candidate generation. Entire
reverse-labelled-root traces match identity-root canonical traces. Independent
stationary card-location audit repeats all8950
physical prefixes and separately enumerates parameter domains. Label-renaming
equivariance covers arbitrary root label permutations mathematically; this
is not brute enumeration of every83-card root.

Controls: an existing N87583-card D33/S8/K37 outlier at raw2 refutes extending
its L1 horizon by one. A different-root n7D2S1K3 control refutes dropping the
common-root premise while keeping distinct first outputs and a nonheader
shared second output. Both fully stationary-replayed with exact state hashes.

Initial producer code mistakenly used T=L+1 as maximum included raw position.
The n5D1S1K2 shared[4,3,1] trace failed only at raw3=T, expressly outside
the frozen[1:T) claim. Corrected maximum to floor((n-D-K)/S)=T-1 in producer
and extraction. Plan/model/claims/budget unchanged; initial script, exact
failure and correction retained. Independent auditor uses a while-before-
wrap bound and replays that boundary counterexample separately.

At next unrun front37/delta37 setting D35/S2/K37, L5: the A3 and B6 matching
five-cell openings each require identical five-input words within their
groups. This is stronger than the previous B6 bound of two surviving panels.
It does not identify named letters or establish the mechanism. Actual full
corpus extraction yields126 overlapping pair/cell
equalities (equivalently37 spanning-star cell ties)
and45 conditional first-swap partner exclusions.
They come from shared prefixes, not arbitrary later isomorph/PT assumptions.
No header-return contradiction was found. These are logical consequences of
one model, not independent statistical replications or a full key count.

Full actual1036 loaded from sole data/corpus.json; no actual key fit or native
SAT run in this experiment. All data exposed/no holdout/p-value/language/
historical-key/PT/solution. N894nativeUNSAT remains an exact-scope prior result,
not proof of this theorem or all37-card-window models. Producer0.033545s,
independent audit0.051634s, each frozen45s guard, no hidden depth cap,
sampling/seed search/budget increase. Exact corpus/root/control hashes and
coordinate convention in input_hashes.json. No statistical null fitted.

Commands: uv.exe run --no-project python -B
experiments/naugam_opening_horizon/run.py, then check.py and report.py.
Next possible action: independently validated redundant horizon channels on
the unchanged physical encoder at D35/S2, gated by full planted recovery.
No such new native test is claimed here.
