# Unknown-alphabet uniform-slope feedback contradicts the three repeated-input hypotheses

**Conditional exclusion only.** A scalar feedback cipher
`x[t+1]=a*x[t]+s(p[t]) mod83`, with one fixed nonzero a and an arbitrary
unknown83-label alphabet permutation q, cannot make all three primary
isomorph windows into the proposed identical input words after their entry
cells. No language, input alphabet size or particular plaintext is assumed.

The hypotheses use the corrected N236 semantics: an L-cell trace is an entry
state and L-1inputs. They do **not** equate Lplaintext symbols or treat a
ciphertext isomorph as an observed plaintext repetition. If those input
identities are false, this result does not rule out the cipher model itself.

## The state-difference argument

Under an equal input word, two starts evolve with difference
`d[t]=a^t*d[0]`. Each window's initial raw labels differ, so d[0] cannot be zero
under a bijection q. No aligned states in these windows coincide. Whenever
both traces repeat a state at relative positions i and j, it follows that
`a^(j-i)=1`. The observed repeat-gap restrictions are:

| Trace | Common-repeat gap gcd | Admissible multipliers in F83 |
|---|---:|---|
| H1 E2[39:71]~E2[74:106] | 1 | 1 |
| H2 E4[57:90]~E5[58:91] | 2 | 1,82 |
| H3 E4[68:102]~W4[71:105] | 1 | 1 |

For example H1 repeats at relative0and17 on both sides. Among nonzero field
values, the order must divide both82and17, forcing a=1. The checker enumerates
all82slopes by their powers rather than assuming a hidden alphabet order.
The intersection across the three traces is therefore only a=1.

At a=1 the difference must be constant throughout each trace:
`q(right[t])-q(left[t])=D_trace`. There are99such homogeneous equations in
83qcoordinates and threeDvariables. A recorded20-term linear combination of
the original equations gives **q(0)-q(3)=0**, with every other coefficient
canceling modulo83. Distinct raw labels0and3 cannot share a value in a
bijection. This is the contradiction, without fixing a numeric gauge or
assuming anything special about zero's meaning.

Every original equation has its window, relative position and raw label pair
stored in result.json. audit.json verifies the coefficient sum directly;
it does not trust a solver's INFEASIBLE status or import elimination. No old
N04result or551,368slope search is used as an executable dependency. Unlike
assuming the observed maps are constant affine actions from the start, the
constant-translation condition here is derived from the stated recurrence and
repeat-gap constraints.

## Boundaries and checks

This is an83-state scalar model whose output identifies its state through q.
It does not cover an83-card deck with a larger hidden state, changing or
input-dependent multipliers, extra clocks/history, nonlinear updates, changing
input-value assignments, or a different interpretation of the windows.
Different initial starts/IVs are allowed by the argument; no first-header
semantics or common panel reset is needed. Input units may be characters or
other symbols; s is an arbitrary fixed function and no26/37-size cap is used.

Before target testing, six fresh supplied-key a=1triples over arbitrary q and
37input values pass the same82slope/3403pair budget without false exclusion.
Their complete keys and input words are replayed independently, proving the
linear equations have a supplied injective solution. The method returns
UNKNOWN_NO_FORCED_COLLISION, not a recovered unknown key. Explicit a=-1period2
and primitive-order/no-repeat controls retain their true slopes; neither is
misclassified as forcing a=1. An inserted aligned equality with distinct entry
states is correctly rejected. These are mechanics/necessity controls, not
statistical nulls or meaningful-text/key-recovery evidence.

The independent checker regenerates all actual source windows/gaps/allowed
slopes, verifies the20-term collision identity against raw-source equations,
physically replays the supplied recurrence keys and edge controls, and rejects
a damaged coefficient list. Producer rank is a diagnostic; the exact collision
certificate alone supports the exclusion. No AllDifferent/ordering search,
language fit or source lookup is performed.

All1036solecorpus cells are loaded/hash-checked; only the three named windows
constrain this subtest. Source coordinates are raw zero-based, header-inclusive,
half-open; relative trace indices are named separately. All targets previously
exposed, whole consistency/no blind split or forecast. Exact corpus/code/plan,
supplied q-skey/input, result/checker and edge-key hashes are retained.

```text
uv.exe run --no-project python -X utf8 -B experiments/uniform_slope_feedback/check.py
```

Fresh audit PASS. No historical mechanism, key, plaintext, language or solution
is recovered; do not promote these conditional repeated-input hypotheses to
ciphertext facts or grow this model after its negative result.
