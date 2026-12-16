# N53 — eliminate hidden ciphertext coordinates before searching source text

This is conditional on deterministic mixed-alphabet ciphertext-autokey, not a
Noita observation. All arithmetic is in GF83:

```text
q(c_t) - q(c_(t-1)) = s(p_t),     c_(-1)=0.
```

q is a bijection on83raw labels and s maps26letters injectively into nonzero
increments. Adding a constant to q cancels. Multiplying q and s by the same
nonzero value leaves raw output unchanged, so q(0)=0,q(1)=1 fixes the affine
gauge without removing a key. The two normalizations concern raw labels, not
plaintext letters.

## From107unknowns to26

For panel m, let C(m,t) be the26component cumulative letter-count vector from
its plaintext beginning through t, inclusive. Summing the recurrence gives

```text
q(c_t) = C(m,t) . s.
```

This equality always resets at the panel boundary; concatenating ciphertext
states across panels would be a different and invalid model.

If a raw label x first appeared at (a,u), any later occurrence at (b,v) gives

```text
[C(b,v) - C(a,u)] . s = 0.
```

Occurrences of raw0or1give C(m,t).s=0or1respectively. These linear constraints
contain only the26s-values. Once they are solved, each first-occurrence count
vector is an affine form for q(x). The independent auditor also reconstructs
the original107variable equations:81unfixed q-coordinates plus26increments.
Agreement on selected affine coordinates is not assumed from the reduction.

Candidate offsets use the source's cumulative count table P:

```text
C(m,t) = P[offset + panel_start + t + 1] - P[offset + panel_start].
```

Only t<floor(2*n/3)enters inference. The source positions corresponding to
suffixes are skipped even though the entire source book is available. Candidate
offsets and whole1036letter lengths are the explicit known-source prior.

## What elimination can and cannot establish

- An inconsistent system is an exact rejection for that offset/model.
- If two q-coordinate forms are identical for every linear solution, q cannot
  be injective. Likewise an increment forced0or two increments forced equal
  refute the deterministic injective s hypothesis.
- Otherwise, a free affine form is UNKNOWN. Nonzero/disequality conditions can
  interact over a finite field; mere linear consistency is NOT compatibility.
- If all83q-coordinates are uniquely fixed and satisfy bijectivity, the wheel
  is recovered in its stated gauge. Uniquely fixed s-values form only a partial
  letter key. Absent/undetermined letters are not filled from source suffixes.

The first surviving offset is frozen before any suffix decoding. A wrong or
ambiguous first survivor fails the plant gate; the method may not select a
different offset using knowledge of truth. All candidates are still examined
to document complete scan scope and aliases.

The scan has no nonlinear permutation optimizer. Its cost is finite modular
row elimination over26variables for each source offset. Producer forward pivots
and independently grouped/reverse-pivot audit yield the same forced-equality
classification; selected q/s are checked separately with direct107variable
Gauss-Jordan equations and coordinate-based decoding.

## Source dependence and model cost

The large reduction comes from a STRONG source prior: one known book, letters-
only normalization, nine consecutive chunks in known order, and one unknown
offset. It is not a blind-language recovery result. Nominal prior key freedom
is log2(81!)+log2(82!/56!)bits before source/model/offset costs. Knowing the
source candidates converts that freedom into constraints; a recovered synthetic
wheel does not establish that Noita uses this book, cipher or panel structure.
