# N212: exact coordinate-gauge removal validated

For a SUPPLIED canonical reserve permutation R, cycle rotations and exchanges
of equal-length cycles can remove duplicate q/S key representations without
changing any possible observed sequence. This is a model equivalence, not
evidence that the Eyes use this model or any particular cycle partition.
No native solver or key recovery is performed here.

Let q map token indices bijectively to slots and S be the active slot set.
For a slot permutation h commuting with R, put q'=h*q and S'=h(S). Then

```text
R^t(q'(x)) = R^t(h(q(x))) = h(R^t(q(x)))
R^t(q'(x)) in S'  iff  R^t(q(x)) in S.
```

Cycle rotations commute with R. Swapping two equal-length cycles with the same
forward offset does too. For any q, rotate every cycle until its least-index
token occupies that cycle's first slot, then order equal-length cycles by
these minima. The construction always exists: every slot has exactly one token,
and minima of disjoint cycles are distinct. It transports S along with q,
preserving its cardinality. Thus this canonicalization cannot remove all
representatives of a feasible key. The algebra proves all-times preservation;
finite fixtures alone are not the proof for arbitrary sizes.

Validation exhausts ALL integer partitions of reserve size m=1..5, ALLq
permutations and ALLSsubsets:28,962cases, checking membership at every t0..2m,
bijections, hR=Rh, support size and canonical ordering. Producer builds explicit
old-to-new slot maps. Independent checker rotates token words on each cycle,
sorts equal-length words, and inverts the resulting slot ordering. All case
receipts agree. The SHA256 receipt covers each exact tuple
[cyclelengths,q,S,h,q',S'] in the documented enumeration, with producer/protocol
and independent checker hashes bound separately. No sampling or fitted choices.

Combined exact input/key/output receipt SHA256:
bbbfc5ad0835cbaa76b6cff69358431d8e7ae86aff618cbb21aadf8cad03bc79.
Two negative fixtures show why an arbitrary noncommuting slot renaming, or
rotating q without transporting S, can change an admitted event. Both failures
are checked independently; no negative is silently treated as a valid gauge.

This suggests future symmetry constraints: each cycle's first slot has its
least-index assigned token, and equal-length cycles have increasing first-token
indices. Encoding and native performance of these constraints are NOTtested
here. The known N211cycle types have 2,448 and26,432 representations per q/S
under the rotations/equal-cycle exchanges, respectively. This duplicate count
does not predict a corresponding speedup or rescue N211's six timeouts.

There is no native query, source fit, actual fit, language, plaintext, crib,
corpus score or cipher exclusion. No actual corpus is used or substituted;
data/corpus.json remains unchanged. All actual data were already exposed.
Coordinates here are zero-based MODEL token/slot indices, not ciphertext
positions. This validation ran while the final N211control was pending; its
protocol, allowance, worker and failed recovery gate remained unchanged.

Commands both terminal exit0:

```text
uv run --no-project python -X utf8 -B experiments/iv_cycle_gauge/run.py
uv run --no-project python -X utf8 -B experiments/iv_cycle_gauge/check.py
```

Audit status PASS_CYCLE_GAUGE_AUDIT. Any native use needs a new frozen record,
independent encoding check and fresh recovery calibration before actual work.
No mechanism, key, plaintext, language or solution is established.
