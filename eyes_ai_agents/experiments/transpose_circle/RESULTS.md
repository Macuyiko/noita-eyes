# Constant-shift adjacent-swap alphabet requires at least37 input cards

The first two-thirds of the Eyes force **at least37 distinct input cards**
under this exact moving-alphabet model, whether the first cell is ordinary
or external metadata. The declared26-card input cap is excluded. Caps37and41
remain UNKNOWN: this necessary lower bound supplies neither a compatible
actual key nor plaintext. No larger or different moving-alphabet family is
excluded.

This is an explicit83-symbol generalization of the implementer's Hutton
version1 with a one-character shift keyword, not the literal published26-letter
scheme or the default/version2 front-card-dependent shift. No connection to
Noita's creator is asserted. Primary source observations:

- [Author's challenge description](https://mysterytwister.org/media/challenges/pdf/mtc3-hutton-01-hutton-01-en.pdf), which includes the front-card-dependent form;
- [Implementer's versioned code](https://raw.githubusercontent.com/GirkovArpa/hutton/master/hutton.js), with version1 using only the periodic password shift and version2 adding the first alphabet letter.

Both directHTTP200byte snapshots retained, never imported or executed. Their
algorithm inspired a new hypothesis; source publication is not evidence that
Noita uses it.

## Model and exact bound

An unknown circle of83unique cards is shared/reset across panels. Each input
cardp belongs to an unknown fixed setS; emit its clockwise neighbourc, then
swap adjacentp,c. Every fixed nonzero shift is equivalent to this neighbour
form with arbitrary initial ordering because83is prime. The zero-shift case
emits its input unchanged and the observed prefix alphabet exceeds41.

Cards outsideS never swap with eachother. Their circular order is invariant,
and each moves one position anticlockwise whenever emitted. For consecutive
such cardsa,b, the common initial gap must be at least
`w[a,b]=1+max_panel,prefix(count[b]-count[a])`. Actual gaps sum83.

Allowing multiple cycles relaxes the true order. Put w on offdiagonal entries
of an83x83assignment matrix and lambda on diagonals. The true hole cycle plus
diagonalsS has cost at most83+lambda*|S|. At lambda2the independently certified
minimum assignment cost is157for BOTHframings. Hence

`157 <= 83 + 2*|S|`, so `|S| >= 37`.

All integer lambda0..83were evaluated as declared. This is an exact necessary
inequality, not a language score, statistical selection or unknown-key fit.
Variable shifts, front-card feedback, independent panel circles, hidden extra
cards, IV state changes and homophonic input selection are outside this model.

| Case | Prefix cells | Necessary support bound |
|---|---:|---:|
| Actual, h0firstordinary | 688 | 37 |
| Actual, h1externalfirst/resetbody | 679 | 37 |
| N242context-preserving control, h0 | 688 | 39 |
| Same control, h1 | 679 | 38 |
| Supplied26-input physical plant, h0 | 688 | 23 |
| Supplied26-input physical plant, h1 | 679 | 24 |

Controls retain N242's copied contexts/segment counts/bigrams and receive all84
lambda evaluations as do both plants and actual. They are not independent
replications or a statistical null. Higher control bounds do not establish a
positive Eyes signal; the model-conditional exclusion uses only the actual
certified inequality. All1036cells loaded;348reserve cells unused. Raw indices
zero-based/header-inclusive/half-open; training full[h:floor(2*n/3)). All data
previously exposed; no blind forecast.

## Validation

Before actual,702exhaustive degree3/4cyclic-order/support/input-word fixtures
pass physical gap identities and brute assignment comparisons. Two supplied
83-card plants with26input cards and seed255001pass full84-lambda procedures.
No blind-key/language recovery claim. Exact initial-circle/support key hashes
and input hashes retained in audit.json; all supplied arrays in result.json.

The first calibration invocation stopped before target evaluation on a tiny
one-hole gap: modulo arithmetic returned0where the full circular gap isdegree.
Original producer retained as run_before_single_hole_fix.py. Only this gap
fixture calculation was corrected; actual model, matrices and planned budget
unchanged. Actual alphabet caps leave at least42holes, so that edge case is
outside the target proof's hole-cycle scope.

Independent checker derives all edge weights by scalar count updates, validates
ALL504integer primal/dual certificates (feasible dual, assigned entries tight,
matching objective), independently replays card positions/true hole gaps for
the full physical plants, regenerates702tiny fixtures with brute matching,
and binds current source/corpus/control/plan/code/result hashes. Fresh auditPASS.
No reliance on native solver status, float tolerance, UNKNOWN exclusion or
post-outcome model extension. Producer time about6.5seconds, no timeouts.

Commands:
```
uv.exe run --no-project python -X utf8 -B experiments/transpose_circle/run.py
uv.exe run --no-project python -X utf8 -B experiments/transpose_circle/check.py
```
Result SHA256f913b8ae50510212618737eeda684f4ffb5b7f1ed47942972fcab3dc3ec8cbcc.
No actual key, plaintext, language or historical mechanism recovered.
