# N66 — conditional harmonic reconstruction, not a cipher identification

Let raw state `C_t` have wheel coordinate `X_t=q(C_t)`. The hypothesized update
is `X_t=X_(t-1)+D_t mod n`, where `D_t=s(P_t)` is one of 26 nonzero increments
for n=83. Noita's mechanism, plaintext or language is not established by this
notation. All first symbols and raw reset0 are retained.

## Exact population identity

If `D_t` is independent of the previous state and has a time-independent
distribution `w`, then

```text
T[u,v] = w[(q(v)-q(u)) mod n].
```

For every frequency k define `f_k(u)=exp(2*pi*i*k*q(u)/n)`. Direct substitution
gives `T f_k = lambda_k f_k`, with
`lambda_k=sum_d w[d]*exp(2*pi*i*k*d/n)`.
Thus the right eigenvectors contain a global cyclic coordinate system. Distinct
eigenvalues identify the Fourier vectors up to complex scale. Since n is prime,
every nonzero k permutes its roots. An anchor phase removes translation and
normalizing q(1) removes nonzero scale, yielding the same affine-normalized q.

This is a sufficient condition, not an equivalence or a necessary IID-language
claim. Some dependent increment processes can also produce this kernel, e.g.
under an independently uniform initial state. Conversely fixed-start finite
samples need not approximate it well. Ordinary text dependence may correlate
the next increment with the state; even IID text yields noisy empirical rows.
There is no justification for treating an arbitrary empirical transition matrix
as an exact conjugated circulant or rejecting the cipher if its eigenvectors fail.

## Smoothing and identifiability limits

For equal-row population counts with row total r, the frozen Laplace rule gives
`P=(r*T+J/n)/(r+1)`. It preserves every Fourier eigenvector: the constant mode
has eigenvalue1 and each nonconstant mode's eigenvalue is scaled by r/(r+1).
Finite counts generally have unequal row totals and non-circulant sampling
errors, so the same exact conclusion does not follow there.

If eigenvalues repeat, an eigensolver may return arbitrary linear combinations
within an eigenspace rather than the desired Fourier phases. A uniform walk
illustrates this: all nonconstant modes can be degenerate and an unknown q
cannot be recovered from that population matrix. This is why exact population
fixtures use three distinct rational weights and a prime n. Unequal uniquely
labelled weights break the multiplicative symmetries that would equate modes.
The test is not a general theorem of identification for every increment law.

The sparse finite source provides only688training transitions over83states.
Neither the population fixtures nor correct eigenpair residuals guarantee
accurate finite-sample phases. Recovery must be measured against unknown-to-fit
full keys, not inferred from residuals, a good profile score or a successful
assignment of every label to some circle position.

## Global root assignment and exact proof boundary

Normalize each eigenvector entry to unit length, anchor at raw0, and assign the
other n-1 labels to the n-1 remaining roots. This is a coordinated whole-key
proposal, not N36/N38's local entropy ascent or N32's symmetric co-column
seriation. Quantized phase costs define a finite integer assignment problem.

Given an assignment, row/column dual potentials satisfying `u_i+v_j<=cost_ij`
with equality on assigned pairs prove its minimum cost. The independent checker
constructs potentials using difference-graph shortest paths and stores them.
This proves the assignment optimum for one supplied eigenvector, NOT that its
phases or resulting q are historically correct or globally best among all q.

All nonconstant returned eigenpairs are considered, subject only to the frozen
zero-component guard. Candidate selection uses the exact profile product
`product_d count[d]^count[d]`, proportional to the profiled IID categorical
increment likelihood after a common factor. It is also the exponential of
N36's entropy objective. Reusing that score does not reuse its optimizer or
claim a likelihood for dependent English. Exact scores do not prevent a wrong
candidate from being preferred.

## Source, controls and outcome interpretation

Four IID-monogram and four actual-book positives isolate the algebra's
assumption from realistic text dependencies. Paired within-panel/split shuffles
retain the same keys and letter histograms but alter temporal dependence.
They are synthetic model diagnostics, not Noita nulls preserving ciphertext
motifs, new historical sources, or independent repetitions of the same book.

Selected q is frozen before truth agreement/suffix support is measured. Support
membership can be near1 for a wrong q with many decoded increments; it is not
letter accuracy. Exact all83normalized positions, support<=26 and the frozen
suffix threshold are separately required. No source text, true q or suffix
counts select the eigenvector/assignment.

Regardless of calibration outcome, N66 authorizes no target fit or letter map.
A pass would motivate a separately frozen full pipeline; a failure remains a
recovery-method limitation, not a cipher/language exclusion. Actual historical
mechanism/key, full meaningful text and distinguishing validation remain the
solving objective. No supplied population operator or eigenvector is a Noita
construction clue.
