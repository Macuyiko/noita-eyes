# N141: exact exclusion of a mod83 Fibonacci-clock contiguous-window family

All6889primers(a,b) are refuted by the688actual prefix cells:6886empty-domain
certificates and3Hall certificates. No survivor, timeout, guessed output key,
plaintext alignment or language fitting. This excludes the explicitly defined
family below for ANY shared output permutation and ANY panel offsets. It does
not exclude arbitrary sparse plaintext code sets, general Gromark schemes,
different moduli/recurrence coefficients, added operations or special headers.

Exact model: q is a bijection on83raw symbols; ordinary first cells at index0;
q(c_m[t])=p_m[t]+beta_m+k[t]mod83, beta_m arbitrary per panel, ALL p within one
contiguous residue window of width<=41. Shift its origin into beta and use
p in0..40. Clock k0=a,k1=b,k[t+2]=k[t+1]+k[t]mod83, same primer reset per panel.
Window cap41 is unchanged from N27; no cap/header/phase/clock retuning occurred.
The N132cached source only suggests abstract Fibonacci-style two-number-primer
Gromark; modulus83, exact recurrence and window policy are OUR explicit model,
not an authenticated Noita algorithm or a complete replay of standard Gromark.

For each primer, compute per-panel D[c]=intersection([0:41)+k[t]) at EVERY
occurrence t of rawc. q(c)-beta_m must belong to this set. Empty D refutes all
q/beta; a Hall deficit refutes any injective assignment. Unknown beta merely
translates a permutation, so these rejections do not fix or assume its value.
Missing labels can fill unused positions and need no additional constraints.
We allow different matchings in each panel as a relaxation. Surviving those
separate tests would NOT establish a shared q or full compatibility; tiny
oracles contain22cases where separate matchings exist but no shared q exists.
No actual survivor was interpreted as a key or decoded text.

The recurrence state permutation has one fixed zero state and41cycles of
length168: every nonzero primer has exact period168. Independent matrix proof
checks M^168=I for M=[[0,1],[1,1]], and det(M^d-I)!=0mod83 for all15proper
divisors d of168, ruling out a shorter nonzero period. Thus these clocks were
outside N62's period<=83screen; N27's fixed-step result also does not itself
refute them. This does not change N62's surviving scopes or prove all clocks
excluded. It is not evidence that Fibonacci is the historical construction.

Frozen constant-forcing corollary: x[t+2]=x[t+1]+x[t]+e with ONE common constant
e reduces by k=x+e to the homogeneous recurrence and beta'=beta-e. Therefore
all common constant-forcing values are covered without another search or added
post-result parameter. This does not cover general coefficient pairs, differing
per-panel forcing/primers or arbitrary per-panel keystreams.

Validation before actual screen:32tiny degree5/two-panel cases, all25primers,
all120output permutations and5phase values per panel. Independent check repeats
96000qchecks/960000panel-phase checks, exact per-panel feasibility and full
shared-q counts.152constant-forcing fixtures agree.32fresh full-size known-key
sources (first zero primer, others random; no retries/coverage conditioning)
replay33152cells and22016prefix slot conditions. True q/offsets/primers are
supplied for calibration ONLY, not recovered blindly. All true primers survive
the necessary test; no source cell or model exception is needed.

Actual plus16globalrawrenamings each enumerate ALL6889primers with identical
finite algorithm and budgets. All17screens give6886empty/3Hall rejections.
Renamings preserve every repeat and are exact equivalents, not statistical
negatives, independent confirmations or evidence favoring another cipher.
Independent checker imports no producer: it calculates clocks by binary matrix
powers, checks every rejection against literal original-position occurrences,
checks all Hall neighbor sets and source cyclic-alphabet replay, and rejects
3damaged primer/time/Hall certificates.117113certificates total checked, of
which6889are actual and the rest transported equivalents. Repeated domain
arithmetic is cached during checking, without skipping certificate bindings.
No global empirical pvalue or independent replication count is claimed.

Audit PASS_ALL_PRIMERS_PANEL_OFFSET_INVARIANT_CERTIFICATES. Exact corpus,
source-lead-cache, code/protocol/report/checker/key/source/certificate hashes
are in report.json,audit.json,sources.json.gz,certificates.json.gz. Commands:
uv run --no-project python -X utf8 -B experiments/fibonacci_clock/run.py and
check.py. No foreign code, native solver, external fetch or historical framework.
All processes completed normally. One later nonessential inspection command
emitted uv cache-permission warnings; no uv/python remained live on inspection,
and the producer/auditor completed normally without model changes or retries.

Full sole corpus data/corpus.json1036cells retained, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
688prefix[0:floor(2*n/3));348suffix unused. All coordinates zero-based,
header-inclusive,half-open; actual data previously exposed, retrospective proof.
No historical key/language/meaningful plaintext or solution. Goal remains active.

No further search in this unchanged window/clock family is warranted. A different
support/clock/reset policy needs independent motivation and a fresh protocol;
it cannot be relabeled as a rescue of this evaluated model. Arbitrary-support
progressive models and other unexcluded families remain unresolved.
