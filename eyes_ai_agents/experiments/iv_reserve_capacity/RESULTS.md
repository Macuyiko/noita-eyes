# N185: two-orbit capacity validated; fresh source gate still fails

The added capacity predicate is sound in the frozen model, but neither fresh
stride2 source view is solved within15000 states. The all-four source gate
fails. ALL664 planned actual/control q-placement jobs remain UNRUN. No new
Noita key, language, plaintext, model exclusion or solution is established.
N183's scoped stride0/41 exclusions and N184's failed gate are unchanged.

The model remains common83-card reset, initial raw IV swapping to top without
rotation, non-top body selection/emission/swap followed by fixed82-reserve
rotation, and a shared support of at most30 selectors. Candidate initial top u
is supplied for source calibration; actual search would require all83. Token
position is q(x_u[t])+a*t mod82 for a bijective82-token q. No language/letter
map, known plaintext, or q/S truth enters search. Body coordinates use
full[1:floor(2*n/3)), t=fullpos-1; zero-based/header-inclusive/half-open.
Full1036 corpus cells load;679 prefix cells fit;348 suffix cells are not fitted.
All actual data have been exposed. Full stream hashes check lineage only.

## Conditional capacity argument

At stride2 every initial token stays in the parity of its initial reserve
position, so q must eventually allocate exactly41 tokens to each parity.
Let e/o count already occupied even/odd ranks, E/O count currently required
even/odd selectors, and let r_x be the number of distinct2*t mod82 for each
remaining token. A selector budget split A/B can accommodate those tokens only
if E<=A, O<=B, A+B<=30, A,B<=41, no r_x exceeds max(A,B), at most41-e of the
remaining tokens exceed B, and at most41-o exceed A. Include ALL unassigned
tokens, including richness0, under dynamic variable ordering.

For this two-bin relaxation the conditions are sufficient as well: a token
with r>A must go odd, one with r>B must go even, and tokens eligible in both
can fill the remaining slots. Since remaining-token count equals remaining
slot count, the two forced counts and absence of ineligible tokens cover
all two-bin Hall conditions. This does not establish geometric placement of
their translated patterns. It is a necessary prune in the geometric search.

At fixed A, increasing B cannot hurt feasibility. The producer may therefore
test only B=min(41,30-A), rather than all smaller B. Exhaustive independent
allocation oracles check this monotonic reduction. The checker uses all A/B
pairs and literal eligibility sets, not that producer enumeration.

Capacity is checked at state entry for stride2; a failing state becomes a
retained capacity-proof leaf. Stride1 does not use the predicate. Existing
first-four MRV still ranks values using only injectivity and union cardinality;
capacity is applied after entering a child state. This placement is material
to resource use: capacity leaves consume the same15000-state budget.

## Frozen fresh source results

| View | Stride | Decision | Rank tests | States | Capacity prunes |
|---|---:|---|---:|---:|---:|
| seed185001 | 1 | SAT | 26077 | 82 | 0 |
| global185101 | 1 | SAT | 26077 | 82 | 0 |
| seed185002 | 2 | UNKNOWN_STATE_CAP | 192127 | 15000 | 14363 |
| global185102 | 2 | UNKNOWN_STATE_CAP | 189175 | 15000 | 14372 |

All four fits retain the SAME N184 resource limits:1m attempted ranks,
15000 states,5 wall seconds checked at state entry. No wall limit was hit;
source search times were about.0029/.0024/.7955/.8235seconds. There was no
retry, extension or seed replacement. Fresh sources mean this is not a paired
causal speed comparison with N184. A large prune count does not establish
recovery capability.

Stride1's frozen q/support equals the supplied normalized source key in both
views and admits348/348 suffix selectors. Key hashes are
3d1e0c1fe77bee9694405fa63a1eb50f2e45102cf58f66bf0d653cf0b894a434 and
8881feb05945b9d200fd8825df5a72318f3617681cd34a2583197099d4e33375.
These are conditional supplied-head mechanical source recoveries, not unique
historical keys or unknown-head recovery. The stride2 supplied true q/S passes
separate prefix checks, so a solution exists in those sources; UNKNOWN is not
UNSAT. Related global views are not independent replications.

## Audit scope

Both producer and independent final checker exit0. Neither final checker nor
audit_core imports the producer, search or N174 decoder. Input source/code
hashes and prerequisite N183/N184 audits are checked. All original source RNG,
two decks/supports and2054 literal physical source body cells are reconstructed.

All20480 n4 used-rank/support/cap/richness fixtures, plus128 n6/n8 fixtures,
match exhaustive capacity/bin-allocation oracles. Their20608-case receipt is
73b043ac9ce2dde3ef2c6c26d84096dfe4f164c3010475d8c6aac1a95c8b2a25.
50 geometric tiny cases compare against3964344 full q permutations, including
nontrivial branch fixtures, composite moduli and zero-richness tokens; all9
retained tiny closed nodes are checked. Zero/one-test interruption checks pass.

Every29989 retained closed source proof node is checked with literal rank sets,
all allowed child ranks, exact child states and independent capacity leaves.
These are partial completed subproofs under UNKNOWN, not complete root proofs.
Five damaged artifacts are rejected, including missing branch, duplicate SAT
q, bad partial proof and a false capacity refutation at a known feasible root.
Reported timings/counters are checked for consistency; not every attempted
search step or counter increment is independently replayed.

The first TWO N182 joint controls and N183 global relabeling remain the
predeclared controls, with audited count/context lineage. Their new q searches
are UNRUN together with actual. There are no target/control decision outcomes,
p-values or frozen target keys. Exact hashes and all four compressed search
artifacts are bound by inputs.json/report.json/audit.json.

Commands:

```
uv run --no-project python -X utf8 -B experiments/iv_reserve_capacity/run.py
uv run --no-project python -X utf8 -B experiments/iv_reserve_capacity/check.py
```

Any follow-up must change inference substantively and freeze fresh calibration,
not increase these budgets or rewrite this failed gate as a success.
