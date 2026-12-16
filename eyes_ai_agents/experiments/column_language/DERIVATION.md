# N68 — what column-language recovery could and could not establish

## Equality information without a wheel

Assume an injective letter-to-slot map s, shared bijection q and shared phase
K[t]. Then at the same t, q(raw)+K[t]=s(letter) implies

```text
raw_m[t] = raw_l[t]  iff  letter_m[t] = letter_l[t].
```

Thus the equality partition of a ciphertext column is a key-independent
constraint on its plaintext column. Using first occurrence in panel order to
number the classes discards raw label names entirely. Even independently
renaming each column's alphabet leaves the worker's input unchanged.

This is deliberately weaker than fitting a shared q/K. With arbitrary
per-position injective substitutions, any letter assignment satisfying the
column partition can be extended to some per-position mapping: at most9letters
are observed in a column, and the remaining letters can take unused raw labels.
That does not mean those mappings are translations under one common q.

With homophonic letter slots, equal plaintext can produce different raw labels,
so the reverse implication need not hold. N68's inequality constraints are
therefore not licensed for the broad homophonic family. N33's caveat remains.

## Concrete non-identification counterexample

At n5and active cap2, consider these raw row pairs:

```text
compatible:   A=[0,1,2], B=[1,2,3]
incompatible: A=[0,1,2], B=[1,2,0]
```

Every column in both has exactly two unequal labels, hence identical class
grids. The first admits q=identity and phases0,-1,-2. The second requires all
three pairs among0/1/2to be adjacent on a5cycle, impossible: a5cycle has no
triangle. Exhausting all120bijections and phase choices verifies the distinction.
The language worker cannot distinguish these two inputs. A readable answer from
this relaxation would need a separately checked mechanical key and distinguishing
validation before it could be considered an Eyes solution.

## Why a whole-column assignment is a valid conditional update

The score is a sum of proper normalized order0/1/2/3Markov log probabilities,
with panel resets. Changing character t in one row affects only terms ending
at t,t+1,t+2,t+3, where those positions exist. A term is wholly within one row,
so it contains only one variable from the changed column. Therefore each
column class's candidate-letter score is additive across its rows and across
the other classes. The only same-column interaction is distinctness of the
letters assigned to different classes. This gives a rectangular linear assignment
problem for the conditional score, not a greedy collection of rowwise choices.

Cached ngram indices use base-Aintegers. Replacing character t by cchanges an
index ending at jby `(c-old)*A**(j-t)`, for0<=j-t<=3. The separate scalar checker
reconstructs each substring rather than trusting that update rule. The cache
is also rebuilt after every complete sweep before a state can be retained.

Independent Gumbel noise is added to CLASS/LETTERedges, not to every complete
configuration. Perturb-and-MAP is not generally exact Gibbs sampling over
assignments; N68makes no posterior/stationarity/Hastings claim. Its success or
failure must be measured as heuristic full-text reconstruction, and exact
conditional assignments do not prove a global language-score optimum.

## Evaluation and meaning limits

The worker uses all1,036synthetic ciphertext cells, including cells conventionally
called suffix. The688/348accuracy split is only a diagnostic partition. It is
not held-out prediction, regardless of whether a trained language model or random
seed was frozen. Synthetic truth is unavailable to worker selection, but the
ciphertext suffix is available and optimized.

Exact-LMsources and independent-book passages test different language-model
assumptions. Same-key panel/split shuffles test dependence sensitivity with equal
budgets, not historical Noita significance or preserved ciphertext motifs.
Per-column raw renamings are exact input invariances, not new independent fits.

Passing a transductive character gate would still not identify q/K, a historical
mechanism or a genuinely meaningful target plaintext. Failing it would not
exclude English, an injective clock or homophonic variants. N68authorizes zero
actual Noita pattern/letter/key fits even if its synthetic gates pass.
