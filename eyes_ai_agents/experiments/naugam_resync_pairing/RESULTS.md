# One physical deck supports both early E1/W1 resets and their actual bridge

N834: **joint local compatibility witness found**. Under fixed Naugam
p83/D33/rightS8/K41, one common starting deck reproduces both E1/W1
raw[1:50),98 cells, with full83-card states equal after raw[25:29) and again
after raw[33:37). The actual prefix raw[1:25), bridge raw[29:33) and common
tail raw[37:50) are included. First raw symbols are external.

This resolves the exact local question left UNKNOWN in N833: the two separate
N828 reset witnesses can be realized jointly, with a common prefix-reachable
entry state and the actual bridge. It does not establish that these resets
occur in the historical cipher or that this key extends to full messages.

## Frozen witness and extension failure

Actual fit returns in43.577 measured solve seconds,43.5682 native wall seconds,
45.010 externally including startup/teardown. The frozen key is in actual.json,
compact sorted-JSON SHA256:
c8110be846c046e082b6a1a77ffc59eb108939c3c4fac220969126cd977de8c7.
Unseen labels fill the remaining slots in ascending order, deterministically.
Four reset input-position words are:

| Panel | Raw[25:29) | Raw[33:37) |
|---|---|---|
| E1 |7,1,23,17|21,29,0,8|
| W1 |20,24,36,40|6,25,33,30|

Each is a physical four-swap word whose entire net update is right rotation32.
These numbers are local input positions, not recovered plaintext letters.

The frozen key fails the preregistered unfitted extension:

- E1 raw50: ciphertext72 would require head48, outside0..40.
- W1 raw50 is legal, but raw51: ciphertext26 would require head78.

No refitting followed those evaluations. This rejects the extension of this
particular completed key, not all possible completions or other fitted keys.
No full-corpus key, plaintext, language, predictive decryption or mechanism
identification is claimed. All target/evaluation data were previously exposed.

## Encoding change

This uses the same actual selected data, source controls, parameters, hypotheses
and budgets as N833. Four distinct output symbols A,B,C,D permit exactly three
disjoint directed neighbour pairings in the entry deck:

1. A->B and C->D; heads x(A),x(A)+8,x(C)+16,x(C)+24.
2. A->C and B->D; heads x(A),x(B)+8,x(A)+16,x(B)+24.
3. A->D and B->C; heads x(A),x(B)+8,x(B)+16,x(A)+24.

All arithmetic modulo83; X->Y means x(Y)=x(X)+33. All four heads must be<41.
Four distinct labels and an injective entry deck guarantee the paired edges
are disjoint. The swaps therefore cancel exactly. This substitutes three cases
for each2241-word table and its internal physical state updates, and preserves
the same full-state reset requirement. It does not weaken reset to equality of
only observed-card positions. Non-reset prefix/bridge/tail transitions remain
fully physical for every observed card. The actual model has4835 variables and
four three-choice constraints, versus N833's6555 variables and four tables.

Preflight physically checks all19920 disjoint-pair geometric cases. Its2208
legal head words equal precisely the four-distinct-output subset of the full
2241-word identity library. The remaining33 words have repeated outputs and
are inapplicable to these actual/control blocks. Independent audit rebuilds
the full library by exhausting68921 three-head prefixes and deriving the
unique cancelling fourth edge, then recomputes all geometric cases using
inverse positions. All exact set comparisons and full-state replays pass.

## Controls, runtime and limits

| Case | Result | Measured solve seconds | External seconds |
|---|---|---:|---:|
| Reused833000 | Physical SAT witness |16.512|17.996|
| Reused833001 | Physical SAT witness |10.274|11.753|
| Actual E1/W1 | Physical SAT witness |43.577|45.010|

ORTools9.15.6755/16workers/no hints/default seed, native60s controls/120s actual,
external subprocess guards90/150s. All exit0 normally, no guards. Search starts
at0.17/0.59/0.23 seconds respectively; all use16workers. Actual response reports
105051 conflicts,859167 branches and7751172 propagations; these are native
response counters, not asserted all-worker totals or distance-to-key measures.
No explicit memory cap is claimed.

The controls and all old performance outcomes were exposed before this encoding
change. The reduced times are observations on these instances, not an isolated
causal or general solver-speed ranking. Controls preserve the reset architecture,
not every actual equality; their first returned keys need not be their true keys.

Independent audit verifies unchanged N833 input JSON, pinned code/corpus/source
hashes, all294 returned-witness cells, all83-card reset states, native statuses,
limits and actual extension failures. It reuses N833's small independent replay
helpers without executing or rewriting its old reports. It does not independently
rebuild every CP-SAT assertion; literal full-deck replay directly certifies the
reported SAT witnesses regardless. No UNSAT/exclusion conclusion is made.

The sole actual corpus data/corpus.json is loaded in full1036 cells; only the
explicit98-cell local problem is fit. Coordinates raw zero-based/header-inclusive/
half-open, external payload index=raw-1. Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Exact input/key/code hashes and native logs are retained in result/audit JSON.

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/naugam_resync_pairing/run.py
uv.exe run --no-project python -B experiments/naugam_resync_pairing/check.py
```
