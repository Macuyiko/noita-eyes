# Frozen key ensembles resolve the observed ambiguity

For the exposed N647 source647000, native projected enumeration reports
exactly two initial decks compatible with training. Both are frozen before
reserve decoding. Only one can decode all reserved ciphertext; it is the
generating key and recovers all363 reserve input codes. This filtering uses
ciphertext validity only, not known input codes or replacement key fitting.
It is retrospective disambiguation, not blind prediction by the earlier
first key. N647's failed gate and unfinished framing scans are unchanged.

Four fresh known-chart sources648000..648003 each have one native-reported
training key, which exactly decodes all363 reserve inputs. No caps or UNKNOWN
occur. Enumeration times are6.239 seconds for the reused diagnostic and
12.101,8.625,15.553,2.943 seconds for the fresh sources. The60-second/128-key
budgets were unchanged. All1815 reserved codes across five sources agree
after ciphertext filtering, including1452 on the four fresh sources.

## Model, projection and freeze

Thirteen-card pivot cipher with supplied arbitrary pair chart, one shared
initial deck, all66 nonpivot head pairs and5 static auxiliary inputs.
No PT ties, language, alphabet reduction, or true-key hint. Common reset
and supplied chart are hypotheses/information not recovered from the Eyes.

The N646 sparse position CP model is fitted on E1,W1,E2,E4,W4,E5 (673
cells). After every witness, all13 initial-position variables receive a
no-good excluding exactly that assignment. Re-solving enumerates initial
decks rather than duplicate internal CP assignments. One worker, pinned
ORTools9.15.6755, seed646, first witness per solve. Enumeration is marked
complete only after native INFEASIBLE; a bounded list is never called unique.

The full deck list and its hash are frozen before W2,E3,W3 (363 cells)
are decoded. Each frozen key either decodes the entire reserve or fails
when an output asks for a card currently at the unreadable pivot. Surviving
keys are selected by this ciphertext-only condition. Consensus emits a code
only when all remaining keys agree, and is withheld if enumeration is
incomplete. Source input codes are compared only after those decisions.

The reused diagnostic is post-evaluation and already exposed. The four new
sources use the unchanged N644 random-chart/common-deck/iid71-code generator
with fresh seeds. They are not plaintext-language samples. There are no
actual Eyes fits in this experiment; all1036 target cells were historically
exposed and loaded for lengths only. Coordinates are raw zero-based,
header-inclusive, half-open. No target plaintext or historical key is claimed.

## Independent audit

All84 exposed small cases are exhaustively checked against4200 physical
initial decks; the entire enumerated key sets agree, not just SAT status.
The independent audit imports neither producer nor source generator and
regenerates5180 source output cells via identity-to-position updates.
All six enumerated large initial keys are physically replayed on training
and reserve, with freeze/key/input hashes and consensus/filter decisions
verified. The original key is present in every complete list. Native large
enumeration completeness is not independently proved; positive keys and
their decodes are fully replayed. The independent auditor dependencies
are hash-pinned in audit.json.

This calibrates uncertainty-preserving known-chart decoding on these sources.
It does not identify an arbitrary chart or establish a mechanism/language.
Any subsequent actual chart-family test must separately state its framing,
calibration reuse, selection budget and scope. No old failure is rewritten.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/pivot_key_ensemble/run.py
uv.exe run --no-project python -B experiments/pivot_key_ensemble/audit.py
```

Exact corpus/plan/engine/generator/source/tiny-receipt hashes are recorded
in result.json, with per-source input/key hashes and frozen candidate-set
hashes. Receipt SHA256:
e583de1a8d42c9eca7a6d0e04bee7396fc1e3c3a3b4ced1fba76ec35f1cfb79a.
Independent audit SHA256:
1540506fb75f7d93aed37194eb8b212cf2797f2c7ed3767cb2981551caaf1ab6.
