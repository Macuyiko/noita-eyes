# Post-evaluation N42 exposure and diagnostic clarification

This note records a limitation found AFTERthe original fit selection/evaluation.
It does not alter any original seed, plant, gate, branch, score or report.

## Exact prior mechanical-key reuse

N41plant seeds are2026102841+100+i; N42plant seeds are2026102842+100+i.
Consequently7of8N42initial-deck/selector-map pairs are EXACTLYprevious N41keys,
despite the newly selected source passages and new fitting seeds:

| N42plant | Earlier N41plant with identical planted_key_sha256 |
|---:|---:|
| 0 | 1 |
| 1 | 2 |
| 2 | 3 |
| 3 | 4 |
| 4 | 5 |
| 5 | 6 |
| 6 | 7 |
| 7 | None |

These are direct hash comparisons of the two reports' complete initial-deck/
selector-map key digests, not similarity of local row identifiers. Source
passages differ. The fitter still receives only raw prefixes and never reads
those truth records, but these are NOTeight independent previously unseen keys.
The exposed key reuse limits the calibration/generalization claim. Do not replace
them after evaluation or relabel the original run as fresh-key validation.
Future calibration needs independently domain-separated key seeds and an explicit
prior-key overlap check BEFOREanyfit, with failures preserved rather than retried.

## Frozen wrong-top selections and known-top branch diagnosis

All8true-top branches reach zero error. A POST-EVALUATIONread-only comparison of
their already frozen best q against normalized planted reserve positions gives
82/82agreement in EVERYplant, including0and5. This was not the original wrapper
selection and it does not repair those two failures. No fitter was rerun and
no branch was selected by suffix or oracle information.

The wrapper's zero-error top sets, in plant order, are:

```text
0: [2,9,56,65,78]     selected2, true9
1: [76]               selected76, true76
2: [41]               selected41, true41
3: [79]               selected79, true79
4: [29,50]            selected29, true29
5: [63,74]            selected63, true74
6: [35]               selected35, true35
7: [77]               selected77, true77
```

Each zero-error branch is a prefix-compatibility witness with a distinct top,
not evidence that all those keys decode English or are historically equivalent.
Plant0's chosen key uses26observed prefix residues versus truth24; plant5's
uses26versus truth23. The true and false zero-error states are not tied by an
established letter bijection. More structural search budget cannot make these
existing witnesses cease to be compatible; additional construction/language
information is a substantively different recovery question.

No new training-support minimizer, top tie-break, suffix threshold or oracle
choice is adopted here. N42's strict all-eight full-key gate remains failed,
N43is not executed, and no Noita/plaintext claim follows from this diagnosis.
