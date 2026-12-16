# N129: stationary-transition ordering capability, supplied114ring

Frozen before stationary-kernel calculation, source generation or fitting. Read
baseline and N23/N24/N32/N36/N37/N38/N125..N128. N128 misses existing solutions;
this changes inference to a directed one-step transition objective and spectral
initialization, not its timeout or known-key hints. The literal community input
ring is a supplied hypothesis, not an authenticated Noita key. No arbitrary-input
ring recovery or creator evidence is claimed.

GENERATIVE CALIBRATION MODEL: exactly N128's114input ring,37characters, unknown
permutation of83output labels, reset0/allfirstsymbols/strictnextoccurrence. NEW
statistical assumption is independent UNIFORM input-character sampling, used
to derive a known stationary input transition matrix P. Real language is not
established or assumed uniform. Even stationarity makes output one-step pair
probabilities circulant; it does NOT make the output process Markov or all
overlapping transitions independent. This is a composite score, not a full
likelihood or significance test.

KERNEL: P[i,j]=1/37 when j is the next occurrence of some character after i.
Power-iterate uniform initial mass to L1difference<1e-14 (maximum100000steps,
otherwise UNKNOWN); record stationary residual. H[d] sums stationary masses
of transitions advancing d, d1..66, on the83output circle. Check exact factor
stationarity of pi(input)/83 over all114*83 joint states. Smooth H by total
epsilon1e-6: h=(H+epsilon/83)/(1+epsilon). W=log(h). No estimated source frequencies,
new kernel family, language weights or retuning after outcomes.

INFERENCE: ciphertext prefix transition count C excludes panel-start virtual
edges (679within-prefix edges across688cells); all actual prefixes retained.
Normalize empirical rows M=(C+.01)/(rowcount+.83). Let lambda1=sum H[d]*exp(2pi*i*d/83).
Compute all right eigenpairs of M; choose eigenvalue nearest
mean(rowcount/(rowcount+.83))*lambda1, ties NumPy index. Sort chosen complex
eigenvector phases to give a permutation of positions. Zero amplitude<1e-12
or noncomplex theoretical lambda1 -> UNKNOWN, no alternate eigenvector search.
Canonicalize raw labels by first occurrence within prefixes, append unseen sorted.

Score J(q)=sum C[a,b]*W[(q[b]-q[a])mod83]. Exactly8restarts*250000proposals:
restart0 spectral phase ranks; restarts1..7 independently uniform permutations.
80%adjacentPOSITION swaps,20%uniform distinct position swaps. Four xorshift32
draws per proposal, including noops: firstpos=r1%83; adjacent if r2%10<8 with
direction fromr3&1, else secondpos=(firstpos+1+r3%82)mod83; accept U=(r4+.5)/2^32.
Temperature5->.05 exponential. Retain first strict best per restart, freshly
rescore all8 maps; no CP-SAT/hard neighborhoods or posthoc proposal variants.

SELECTION: enumerate all83cyclic position shifts of each of8 retained qmaps.
Decode prefixes using positive output distances, cumulative input position and
backward-gap validity. Choose smallest(total invalid prefix emissions,
sum squared positive gap excess, negative freshJ, restart, shift). Freeze before
suffix evaluation. No truth-based phase alignment or lettering. This is exactly
664candidates from a bounded heuristic, not complete output-order search.

BUDGET:2000000proposals/fit, at most8fits (four originals/four conjugates).
Single worker at a time; worker90s checked between restarts, parent120s owned
process-tree kill/reap. UNKNOWN if interrupted; no retry/budget increase. Record
all seeds,8best maps/initial maps/counters/scores, eigenpair choice and residual,
all664prefix selection records, complete frozen text/key/input/code/model hashes.

CALIBRATION: four NEW domain-separated output orders and iid-uniform37character
texts at full canonical9lengths, no coverage/key/carrier retries. First2originals
must each have zero prefix physical violations and >=90%exact characters on
BOTH688prefix and348suffix. If either fails, remaining2originals/4conjugates UNRUN.
If both pass, remaining2; if all4pass, four independent global raw renamings with
SAME fit/selection budget/seed. These are equivalent-model checks, not negative
significance controls. NO actual Noita fits in this capability experiment even
if all pass; any downstream pipeline requires a separately frozen trial.

After freeze, report true qidentity and best-translation circular-position error
as DIAGNOSTICS ONLY; any truth alignment is oracle analysis, not selected key.
Report supplied truekey J relative to retained keys after selection, without
refitting. Uniform random sources are not English or independently replicated
language resources. Initial resets make finite prefixes nonstationary; do not
silently discard transitions or tune smoothing/window from this evaluation.

PRECHECK: all114physical next-character transitions/row sums; stationary joint
flow/kernel identities;128random tiny count/kernel/permutation cases compare
all swap deltas with full rescoring;16short128proposal traces CPUreference versus
compiled loop including RNG/current/best/counts. Global raw-permutation covariance
of score/counts and circular-shift invariance checked without significance claims.
Independent audit all source traces/eigen residuals/profile scores/candidates/
selection/inputisolation/budgets/gates/hashes and three damaged artifacts.

SOLE actual corpus remains full1036 data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Only canonical lengths used; prefix full[0:floor(2*n/3))688, suffix348. Coordinates
zero-based/header-inclusive/half-open. All actual data and input ring exposed;
fresh output keys/text generated now. No external-source execution, plaintext
crib, actual key/language/solution or broad family exclusion. Ledger/verifyafter.
