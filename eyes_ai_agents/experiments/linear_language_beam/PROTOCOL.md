# N55 — source-free language beam with exact affine cipher constraints

## New method and unchanged objective

N53showed that guessed plaintext turns mixed-autokey key recovery into linear
equations; N54rejected one book/chunk conjunction, not the cipher. Now generate
plaintext hypotheses from a frozen language model rather than a candidate book.
This is a substantively different constrained decoder, not a longer N23/N24/
N36/N38optimizer, a source/chunk/header change rescuing N54, or a new corpus.

Cipher hypothesis unchanged: q is a shared83permutation, q0=0,q1=1; s assigns
26English letters distinct nonzero increments. q(current)-q(previous)=s(letter)
mod83, previousRAW0reset each panel, ordinary first cells. No supplied words,
source offsets, plaintext alignments, homophonic increments or header exceptions.
Neither this mechanism nor English is established for Noita.

Question: can a language-guided beam recover unknownq/s and meaningful text
without the known-source prior that made N53easy? Failure is UNKNOWN for this
cipher/language, never exclusion. The full historical mechanism/key, meaningful
nine-panel plaintext and distinguishing validation remain the requested goal.

## Frozen decoder

Training schedule: all firstfloor(2n/3)cells per panel in canonical order
E1,W1,E2,W2,E3,W3,E4,W4,E5 (688total), one complete panel prefix then the next.
No alternative order or target-specific plaintext grouping. All1036canonical
symbols load only for integrity/shape checks from unchanged data/corpus.json,
SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Zero-based/header-inclusive/half-open. No Noita equation/fitting is authorized
in this calibration record EVEN IF the method passes.

Maintain affine forms in26initial unknowns for each knownq-coordinate and each
letter increments. Initially s_j=e_j,q0=0,q1=1; otherqlabels are UNKNOWN. At a
new raw label, set q(current)=q(previous)+s(letter). At a previously seen label,
add that equality. Pivot on the LOWEST nonzero free-variable coefficient and
eliminate it from all forms. A nonzero constant equation is inconsistent.
Reject if two knownqforms are identical, an sform is identically0, or two sforms
are identical. These are exact NECESSARY rejections; absence of forced collisions
does not prove a compatible finite-field assignment. Free forms stay UNKNOWN.

Language: unchanged N06en_letters model, pinned Holmes source, first70percent
training, original smoothed quadgram conditional scores and unigrams. For first
3letters of EACHpanel use log(unigram); subsequently use the frozen conditional
quadgram logscore. No KL term, word list, source window, prefix crib, semantic
filter or target-specific parameter. Sum logscore over guessed training letters.

Beam width EXACT256. For EVERYparent in retained beam order, test ALL26letters
in alphabetic order, including guesses that immediately contradict an equation.
Retain top256necessary survivors by descending accumulated score, then parent
index, then letter index. No random seed/restart/dedup/oracle hint/alternate beam.
If no survivor, statusUNKNOWN_BEAM_EMPTY; retain the previous best prefix only
as a diagnostic, NOT a fitted full-length plaintext. Budget exhaustion is
UNKNOWN_BUDGET, never a key or exclusion. No repaired seeds/width/order/objective.

Hard cap4600000tested parent/letter extensions PERplant, counting invalid ones.
At most26*256*688=4579328extensions per full fit (earlier frontiers are smaller),
so this cap cannot truncate a normal complete run. At most8fits/36800000budget.
No realtime/native-conflict ceiling is claimed. Warm compile on tiny examples
before timing. Exact counters/frontier widths/rejection counts/parents/letters/
scores/final affine forms are retained. Hash collisions may speed comparisons
but must be confirmed by exact vector equality before rejecting.

Select highest training-score state only if ALL688cells were processed. Freeze
its uniquely determinedq/s entries before full1036decode and348suffix evaluation;
never fill unknowns from truth. If the beam dies, report no full candidate/key.

## Fresh recovery plants and exposure

Eight plants, Random(seed('plant',i)),i0..7. Seed=first4SHA256bytes big-endian
of N55|2026102955|role|i masked31bits. Draw q=[0,1]+sample(2..82,81), then
s=sample(1..82,26), then an offset uniformly from the entire pinned normalized
Frankenstein range admitting1036letters. Generate nine canonical panels with
reset0. Keys/offsets/plaintext NEVER enter the decoder arguments; only raw
training schedule and frozen Holmes language tables do. No finite source index
is searched. Both resources and some excerpts were exposed before; no claim of
unseen author/resource. New key hashes must differ from N53/N54and each other.

No resampling. If prefix raw coverage is not all83, UNKNOWN_COVERAGE/no fit.
Require ALL8to finish, recover exact83normalizedq, exact s for every prefix-used
letter, zero mechanical training errors and>=90percent CHARACTER accuracy on
BOTH688training and348suffix cells. Unknowns count wrong, not guessed from
plaintext. Even passing this calibration requires a separate target/control
protocol; do not silently fit Noita or reinterpret a partial prefix as success.

Post-run diagnosis is preregistered: use saved beam parent/letter traces ONLY
after selection to locate the first depth where the true training prefix is
absent. Truth is never passed to the native decoder, used for rescue, or used
to alter scores/parameters. Score true prefixes separately without new search.

## Preflight and independent audit

Before full fits:128random tiny GF5affine-update paths compare against exhaustive
original q/s assignments; include zero, duplicate increment, qcollision and
constant-contradiction cases.32binary-language, degree5tiny beam cases with
width>=allprefixes compare ALLfrontier survivor paths/scores with independent
literal direct q/s linear/disequality closure, retaining finite-field UNKNOWNs.
Check invalid budgets0/1, exact complete budget, parent/letter/score corruption,
and raw-suffix mutations leaving training inputs/selection unchanged. Preserve
all preflight failures and run zero full fits if a gate fails.

Independent checker imports no producer/native beam code. For each selected or
last-diagnostic path reconstruct original107variable equations, affine q/s
projections and direct coordinate decoding; scalar-check every retained trace
prefix's score and exact counters/schedule/budget/key/source hashes. Tiny oracle
tests verify necessary pruning; full audit does NOT claim global search
optimality or independently replay every rejected full-size child. Disclose
that coverage limitation rather than certify all discarded hypotheses.

Full8plants need no real statistical controls because target fits remain0.
Use all32tiny oracles as exhaustive matched budgets, plus16global raw renamings
fixing0/1of tiny cases to verify mechanical affine equivalence, not new language
replications or unknown full-key recovery. Exact full synthetic input/key/LM/
binary/source/protocol hashes and all UNKNOWNs belong in results.

Append scoped ledger, review only ledger manifest hash, run python -B verify.py.
Do not alter N53/N54original files, failed audit invocations or source results.
No compatibility witness, calibration pass or green baseline completes the goal.
