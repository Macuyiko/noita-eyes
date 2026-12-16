# Affine chart scan: generated chart found, predictive gate fails

The600-second calibration scan finds the generating affine pair chart
(a,b)=(51,62) without prioritizing it. It finishes all6806 header-inclusive
h0 chart cases, with that chart the sole native-reported training survivor.
However, its first initial-deck witness is not the generating deck and
fails the reserve. The other two framing scans are incomplete. The
registered gate therefore fails for two reasons; actual Eyes search is
unrun. No target chart, key, plaintext or exclusion is claimed.

## Model and search scope

Decode numeric eye c as v=(a*c+b) mod83, a1..82,b0..82. Values0..77
label lexicographic unordered pairs of13 card identities;78..82 label
five static auxiliary inputs. Emit identities at nonpivot heads i<j and
update0<-i,i<-j,j<-0. All66 heads are permitted and auxiliaries leave
cards unchanged. Every panel shares one unknown initial deck. No PT
equalities, language, small input alphabet or numerical crib is supplied.
Common reset and packed affine charts are hypotheses, not established facts.

All6806 charts are considered separately for raw payload offsets0,1,2,
20418 configurations. Colexicographic ordering of pairs is also covered up to
identity reversal and affine v->77-v; the opposite fixed three-cycle is
conjugate under reversing nonpivot positions. These equivalences do not
cover arbitrary charts or input-dependent orientations. Independent checks
verify all78 pair-rank identities and286 position-conjugacy cases.

The prechecks use training panels E1,W1,E2,E4,W4,E5 only: pair-only
repeats, full initial-pivot coverage and common pair-prefix fork coverage.
They save raw witnesses. Unchanged auxiliaries permit deletion when
testing common pair prefixes. Remaining charts receive a5-second sparse
CP check on first40 pair events per training panel; an INFEASIBLE report
rejects that prefix. Other statuses proceed to a60-second full-train
check if budget remains. All solves use pinned OR-Tools9.15.6755,
one worker, seed646, first witness only. Total budget is600 wall seconds,
including preprocessing and model construction. No retries or cap changes.

All keys are frozen before reserve W2,E3,W3 is decoded. The first key in
deterministic(h,a,b) order is the selected witness. Reserve data never
screens or fits it. The generating chart/deck is used only for source
creation and subsequent evaluation, never to prioritize chart trials.

## Calibration outcome

Fresh physical source647000 uses target lengths, a random affine chart,
random common initial deck and iid71 inputs. The scan stops after600.02
seconds (final bookkeeping/serialization is outside native solve time):

| Outcome | Configurations |
|---|---:|
|Native prefix INFEASIBLE|8339|
|Pair-repeat certificate|6048|
|Common-prefix fork certificate|21|
|Full-train witness|1|
|Unprocessed at wall cap|6009|

h0 is complete:4593 native prefix rejections,2212 pair-repeat certificates,
one survivor. h1 has3746 prefix rejections,1918 pair-repeat certificates,
1142 unprocessed. h2 has1918 pair-repeat and21 fork certificates,4867
unprocessed. These are dependent configurations, not statistical samples.
Large native infeasibility reports are not independently proved here.

The first witness has the correct chart but swaps initial positions7 and8
relative to the generating deck. Both keys physically replay all training
ciphertext. Their decoded training selector codes agree at only484 of673
cells. All71 generating input codes occur in training;21 codes map to
multiple decoded codes under the wrong key, so this is not simply a global
renaming of the plaintext alphabet. No claim that only two compatible
initial decks exist is made.

Under that frozen witness, W2 first differs from generated input at raw4
and becomes undecodable at raw28 when a requested pair includes the pivot.
E3 and W3 remain physically decodable but first differ at raw6 and0,
respectively. These post-evaluation diagnostics are saved in ambiguity.json.
They were not used to select a replacement key or repair the gate. The
generating deck remains a second independently replayed train-compatible
key, establishing actual training ambiguity for the supplied chart.

N646's four exact given-chart recoveries remain valid for those sources;
they did not establish identifiability for every source. This fifth source
shows why a first witness cannot generally be treated as a recovered key,
even after a correct chart is found. The ambiguity affects fitted input
codes as well as held-out behavior.

## Independent audit and boundaries

The independent audit imports no producer/framework. It regenerates all
1036 source outputs using identity-to-position updates, reconstructs all
20418 numeric charts/framing bindings, verifies6069 raw rejection
certificates and8340 native input bindings, and physically replays the
positive training key and frozen reserve behavior. It checks key/source/
input hashes and the saved witness-set freeze hash. Large native search
or UNSAT trees are not independently replayed or certified. Unprocessed
configurations remain UNKNOWN; they are not rejected.

Training has673 raw cells and reserve363. All1036 target cells are
retained, historically exposed, and used only to supply source lengths
because actual admission failed. Coordinates are zero-based/header-
inclusive/half-open, with named payload offsets. Arbitrary charts,
header-dependent panel resets, card-changing auxiliaries, and other update
rules remain open. This is neither an Eyes decryption nor a family exclusion.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/pivot_affine_chart/run.py
uv.exe run --no-project python -B experiments/pivot_affine_chart/audit.py
```

Exact corpus, plan, engine, generator, producer and dataset receipt hashes
are in result.json. Per-source input/key hashes are in source.json; every
positive recovered key has its own hash in control.json. Receipt SHA256:
11e6b56c34ddd672533ffe5bc9214608c4b6f0b583d5a112bcbd6cb0a26264e3.
Independent audit SHA256:
3fe6bbd7c4f55e6af102c225ff3bfebca90e328e99c9095c050f439ec0b44171.
Post-evaluation ambiguity-certificate SHA256:
a3532cb248e216ec4f0dd13de366cc1caf1e563ca0d6e36182773e8a9f6d7383.
