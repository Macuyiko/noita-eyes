# N694: independent solver agrees; one three-hypothesis subset has a witness

CryptoMiniSat5.18.0,16threads, independently returns UNSAT for the exact frozen
N693 full actual CNF in32.605seconds wall time (32.283native). Thus two solver
libraries agree on the conditional rejection, across integer and direct Boolean
encodings. There is still no independently checked full-size UNSAT certificate;
N693's rejected proof remains rejected.

The weaker model omitting hypothesis1 admits a complete68-label endpoint
chart in1.386seconds. This is a constructive, independently replayed result.
It does not repair or change N692's failed full model.

| Omitted equal-input hypothesis | Native result | Wall seconds |
|---|---|---:|
| None | UNSAT |32.605|
|0: E2[40:71)~E2[75:106)|UNKNOWN|90.397|
|1: E4[58:90)~E5[59:91)|SAT, verified witness|1.386|
|2: E4[69:102)~W4[72:105)|UNKNOWN|90.334|
|3: E1[34:50)~W1[34:50)|UNKNOWN|90.406|

Each call has the same90second native limit/default options/no hints. UNKNOWN
is neither incompatibility nor support for preferring another equality policy.
The positive case does not establish that hypothesis1 is false or the others
are true. In particular, it is not evidence that this is the only repair.

## Precise scope of the relaxation

Model remains68 distinct raw labels embedded injectively into72 ordered
distinct pairs on9 cards. Three unknown S9 actions and one four-type canonical
stutter act on both endpoints; all structural/gauge clauses remain. Remove
only endpoint equations for one aligned-passage hypothesis. Exact removed
clause counts are4212/4536/4374/792, respectively. No structural injection,
bijection, unequal-endpoint or coordinate-swap clause was removed. When the
stutter equations are absent its unused type selector imposes no chart limit.

All cases keep the original68 labels in the off-diagonal72 class. Removing
one map can break their connectivity, so subset UNSAT would not exclude a
broader formulation admitting some labels into diagonal/auxiliary classes.
The positive case, however, constructively fits the three remaining maps
within this same fixed class. It includes a joint reversal with4external
partners, derived from endpoints rather than frozen from N691.

IMPORTANT: omitting one hypothesis drops an entire aligned passage, not one
character equality or one map entry. The returned witness fails27of28 entries
of the omitted E4/E5 map under its supplied unused action. This is a frozen
diagnostic, not a minimum-repair result. Whether one or a few map entries
would suffice remains untested here. A fitted relative-action witness also
does not specify full cipher history, input alphabet, static83-label chart,
plaintext or historical mechanism.

Sole actual corpus data/corpus.json remains1036 symbols. Coordinates above
are raw zero-based/header-inclusive/half-open. Equal-input interpretations
remain hypotheses. All target data/status and control fixtures were exposed;
this is neither blind prediction nor statistical evidence of plaintext.

## Calibration, audit and receipts

All8 tiny full-chart oracle decisions reproduced:4SAT,4UNSAT. Both exposed
full-size source controls recovered and replayed complete charts in0.384/
0.546seconds wall time, with the identical16thread/90second configuration.
Native phases/branch counters are not exposed by this binding; none invented.
All children exited cleanly. Total run308.614seconds, under700second plan.

Independent auditor reconstructs removed equation clauses from literal
semantics rather than ownership classification, checks their exact indices,
complete retained clause order and hashes, all returned models against every
retained clause, endpoint action replay, full source truth satisfaction,
raw actual windows and witness hashes. Audit PASS; independent_unsat_certificate
explicitly false. Source input clauses remain byte-identical to N693.

- Result SHA-256: `bcd29ab710e5bb4935d379feacbc9c51391020f953b1ad9654fa4886b4d10f0f`.
- Auditor SHA-256: `69068f7f9c36fdfb08b6894f20f5b32361fd4cae3e7202613f4381457f0fc18f`.
- Omit1 witness (canonical JSON chart+actions) SHA-256:
  `ac8360e669f0a5fc29c3db3f488a8d4bb71790851bbfb41f3047a837b1d97332`.

Exact corpus/plan/producer/prior receipt hashes are in result.json, each case
records original and retained CNF/metadata hashes; audit.json records every
positive witness hash. Run run.py with pycryptosat5.18.0, then standard-library
audit.py, through uv/Python -B.

The useful next question is quantitative minimal repair or a concrete
full-history mechanism. Native timeouts do not justify selecting one passage
as false; this arbitrary chart cannot yet be promoted into a simple intended
encoding or meaningful decryption.
