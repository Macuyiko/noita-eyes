# N703: joint repeat-safe chart fits, but needs face reflections

The necessary S3model fits all four partial maps AND every unread-pivot
no-repeat-card condition on the full nine-panel body corpus. The actual fit
takes11.998seconds. Its fixed partition, however, has an exact C3orientation
contradiction. Thus it is NOT a key for the rotation-only recipe. No full
recipe key, input history, language or plaintext was recovered.

This does not repair N702's rejected frozen chart or exclude allC3charts.
It is a new prospective search with the recipe consequence included from
the outset, and returns a different, still insufficient candidate.

## Joint necessary model

All83labels partition into27triples+aux2. Four arbitrary quotient permutations
and independent S3face bijections replay the raw maps. Auxiliary labels must
be individually fixed by every partial map; no prior pair supplied.

The recipe's auxiliary inputs leave normal state unchanged. After deleting
auxiliary outputs, consecutive normal symbols cannot be faces of one card.
Without guessing the auxiliary pair, for every body interval with at most2
distinct interior raw labels impose:

```
endpoints_different_card OR endpoint_is_auxiliary
    OR some_interior_label_is_not_auxiliary
```

This encodes the filtered-normal condition exactly. Intervals with3distinct
interior labels cannot be allauxiliary. Actual2591distinct intervalguards use
1783endpoint-equality variables. The actual4365-variable/11305-constraint
model uses first-use block names,16workers,seed703,defaults,no hints,120second
total budget. Search starts1.28seconds,reported243917branches/29387conflicts,
11.883native seconds. Full driver20.894seconds.

All four raw0-based/header-inclusive/half-open hypotheses unchanged:
E2[40:71)~E2[75:106),E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105),E1[34:50)~W1[34:50).
Map domains26/29/27/13,95distinct map entries. Taboo uses explicit body[1:L)
necessary subset, not established header semantics. Soleactualdata/corpus.json
remains1036symbols, previously exposed. Equal-input interpretations hypothetical.
No blind prediction or independent meaning identification.

## Exact cyclic obstruction and reusable constraint

Three fitted triples are incompatible with rotations in any orientations:

```
A = [13,45,69]
B = [3,4,72]
C = [17,44,60]
map0: A -> B, parity0  (13->72,45->3)
map1: B -> C, parity0  (3->44,4->60)
map2: A -> C, parity1  (13->60,69->17)
```

Each two-face observation determines the entire3-face bijection uniquely.
With orientation bits s, the three equations require sA=sB,sB=sC,sA!=sC.
XOR gives0=1. The longer stored odd walk reduces to this triangle after
duplicate edges cancel. It rejects this partition exactly, independent of
unobserved quotient completions, block names or initial states.

Any C3candidate must break at least one of these three triples. This is a
valid future separation cut: forbid simultaneous co-card membership of all
three listed triples. This cut was NOT fed back into N703after evaluation;
no key reselection or rewritten success. A prospective C3search could add
such cuts as it finds orientation contradictions.

## Recipe-generated controls and independent audit

Fresh703000/703001 are full1036-symbol message streams encrypted by N702's
actual rotate+swap prototype. Input-selector groups are shared at all four
aligned windows. A random static83-symbol chart and per-panel initialstates
are hidden from the fitter. W1entry state is constructed as a sparse C3relative
transform of E1entry (two card3cycles and a face twist); reversing its known
prefix derives W1's initialstate. This is prefrozen control construction,
not target-based repair or a supplied key.

Both controls recover S3partitions satisfying every map and temporal guard
in4.235/4.519seconds. The first fitted partition admits C3orientation; the
second does not, despite its data having a known C3recipe-generated truth.
This explicitly shows the current relaxation is NOT calibrated full recipe
key recovery. The source gate was for the necessary S3model, as frozen inPLAN.
The subsequent C3diagnostics are reported separately, not silently admitted.

Eight tiny2triples+aux2fixtures enumerate280partitions each,2240total. Two
independent3cycles and a blockswap force unique normaltriples;4legal alternating
streams fit,4same-card/different-face negatives cannotfit. Native decisions
match the exhaustive predicate. Oneworker only for tiny encoding checks.

Independent audit reconstructs every control stream with flat face-slot
packet operations, verifies shared input words and sparse entry-state relation,
known C3truth actions, alltiny partitions, rawactual maps and every temporal
guard by an independent exhaustive interval scan. It checks all returned
partitions/counts/quotients/full83lifts/fixedaux, filterednormal taboos, input/
key/code/log hashes and all C3positive or odd-cycle negative certificates.
Audit PASS; no native UNSAT proof needed for the constructive S3witness or
the exact orientation contradiction. S3compatibility plus temporal guards
does NOT prove decoded input selectors equal at the aligned windows, nor
establish a single intended physical history.

- Result SHA-256: `afbf16b862e7fde228fa76837b545208ee1cdd96db8bf8ba0ade4c8d04048afd`.
- Auditor SHA-256: `d7a8fa71e6aac776435627cf1050f9480693cc5ef346f3d92283f3793797f05f`.
- Rotation auditor SHA-256: `fd7c0d1724c051c7248118e7405ce77713106d39dccdc8b2b4fb1b7f2a4a633e`.
- Actual necessary-partition witness SHA-256:
  `e45fe174caffb1dc1aad76b3dc21ca909de0002f96440dbe40b363ce2e4c1138`.

Exact corpus/plan/producer/fitter/codec/rotation-helper/source hashes are in
result.json. Native models/logs and guard sets have individual hashes. Run
run.py with pinnedORTools9.15.6755, then standard-library audit.py, Python -B
through uv. Next useful inference is enforcing cyclic orientation during
search (using valid odd-cycle cuts), rather than accumulating arbitrary
S3witnesses and checking them afterwards. The Eyes remain unsolved.
