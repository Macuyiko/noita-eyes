# Safe local cuts reduce the exposed216-key orbit to four representatives

The proposed conditional symmetry constraints retain four of source650000's
216 proven equivalent chart keys. Every source orbit member normalizes to
one of those four; none of the source plaintext-pattern class is lost.
This is a representation reduction, not an actual cipher exclusion or a
large key-recovery result. Multiple representatives remain, so it does
not justify requiring unique raw chart enumeration.

## Rule and existence proof

For each hidden card vertex, list incident ciphertext eye labels. Two
different vertices share exactly their one common edge label, so their
first-two-label signatures cannot coincide. Encode the signature as
T*first+second, where T is the output alphabet size. For adjacent nonpivot
positions i,i+1, require increasing signatures if that head pair is not
in the allowed input set.

An unused adjacent pair can be swapped without reversing any allowed
generator orientation, by N652's conjugacy argument. The swap exchanges
only those vertices' incidence signatures. A lexicographically minimal
signature vector in the finite renaming orbit cannot have an unused
adjacent inversion. Therefore at least one representative satisfies all
cuts. A greedy sequence of permitted inverted swaps terminates: each
adjacent swap decreases total preference inversions, at most C(n-1,2).
No claim of one unique normal form is made.

The native implementation adds an inverse-chart channel, minima for the
incident eye labels and a second minimum after excluding the unique first.
Each order cut is guarded by NOT used[adjacent_head]. Used flags retain
their existential allowed-alphabet interpretation, including unseen input
symbols. For a chart-only key, full-ciphertext filtering must count observed
codes union every adjacent-head code whose signatures are inverted; these
are the minimum allowed inputs needed to disable violated order guards.

The source model grows from40123 variables/100567 constraints to40544/
101073, adding421 variables and506 constraints. It passes native validation.
This says nothing yet about unknown-key solve time.

## Checks and calibration-label alignment

All124468 combinations of allowed-head subsets and total preference orders
at sizes3..6 retain a cut-satisfying representative. An independent audit
enumerates valid position orders and checks their lexicographic minima,
using neither producer normalization nor native solver search.

All216 source numberings are normalized and physically replayed on223776
source cells. The maximum observed normalization length is nine swaps;
the original numbering needs five. Four final representatives occur.
Known-assignment native kernels check all216 source charts and40 fresh
small charts/palettes:29 SAT,227 UNSAT, exactly matching direct signature
checks. These256 fully assigned oracle checks use one worker, not a hard
recovery search. No large unknown-key solve or actual Eyes fit occurs.

For each normalized source numbering, a single injective label map is
derived from673 training inputs after freezing the chart, then frozen
before applying to363 reserve inputs. All216 aligned reserves match
exactly (78408 code comparisons). This is an exposed-source evaluation
test, not a fresh recovery or language result. The N647 spurious witness
fails the consistency/injectivity check and is still rejected. A future
prospective recovery test must use this frozen rule; N650/N651's no-key
UNKNOWN results are unchanged.

The independent audit confirms the entire source orbit, signatures,
normalizer outputs, physical decodes, training-only alignment hashes and
kernel decisions. Native search traces are not independently replayed.
All actual1036 corpus cells remain historically exposed and supplied only
source lengths. Coordinates are raw zero-based/header-inclusive/half-open.
No plaintext word equality, language, actual key or puzzle solution is claimed.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/pivot_head_canonical/run.py
uv.exe run --no-project python -B experiments/pivot_head_canonical/audit.py
```

Exact source, orbit, encoder, helper, plan and producer hashes are stored
in result.json. Receipt SHA256:
73b44854d0eec5122e3ec6bf3f10157ba24a692f574561077fa2ff1f71c8d77e.
Independent audit SHA256:
705fbdb044938f314350dbcc30cf38e6301a9c6d130b969f797627473b729590.
