# Fixed pair-step clock with two auxiliary steps: no fit

All1573 invariant auxiliary classes fail the registered model at raw
payload offsets0,1,2. The model allows all five constant pair-step clock
rates mod5, all24 wheel charts up to rotation, and all10 nonempty sets of
one or two nonzero auxiliary steps. This is a new coupling test; N640's
uncoupled failure is unchanged.

## Exact semantics and assumptions

Pair inputs emit an unordered identity pair in the N635 two-varying-head
pivot construction, then advance auxiliary phase by lambda mod5. An
auxiliary input instead advances phase by s in S and emits its wheel
label; it leaves the cards unchanged. |S|<=2 and0 is not in S. Both the
wheel chart and pair chart are arbitrary/shared; panel starts and phases
may differ. No language or actual alphabet size is inferred from the
illustrative35-pair-head plus2-auxiliary-input instance.

For consecutive auxiliary outputs at raw i<j, the observed phase
difference must be lambda*(j-i-1)+s mod5. All intervening outputs are
pair outputs. This equation is necessary regardless of the unknown pair
chart or pair head count. Repeated auxiliary outputs are allowed when
intervening pair steps supply the required phase change.

The four corrected repeated-input-word hypotheses are
E2[39:71)~E2[74:106), E4[57:90)~E5[58:91),
E4[68:102)~W4[71:105), E1[33:50)~W1[33:50),
using offsets1..L-1. They restrict the auxiliary class to one of1573
unions of observed relative-map components. Restricted auxiliary maps
must extend to constant wheel shifts. These equalities are plaintext
hypotheses, not ciphertext facts. All1036 corpus symbols were retained
and previously exposed. Coordinates are raw zero-based/header-inclusive,
half-open; each payload offset is explicitly named.

## Outcome and certificates

At each framing,1320 classes have an auxiliary-only consecutive repeat
whose raw distance is1 mod5. Its intervening pair count is0 mod5, forcing
s=0 for every lambda and chart. The producer saves a raw witness
[panel,first_position,last_position,eye] for each such rejection.
The remaining253 classes fail full chart/clock/step enumeration.
No survivor, cap, timeout, native solver, refitting, or predictive target
claim occurs. The registered step cap was not enlarged after evaluation.

This excludes the constant pair-step clock with at most two nonzero
auxiliary steps under the four repeated-word hypotheses. It does not
exclude three/four auxiliary steps, zero-step inputs that permit doubles,
pair-input-dependent clock rates, card-dependent readout, or the broader
pair-output/XGAK families. It does not identify actual auxiliary symbols
or prove the cipher has such a five-symbol class.

## Recovery and independent checks

Four fresh physical sources641000..641003 have random pair/wheel charts,
independent starts/phases, nonzero pair clock rates, and two nonzero
auxiliary steps. Uniform37-input words over35 pair heads and2 auxiliary
inputs are copied at the four corrected windows without conditioning.
The full target enumeration budget is used. Their invariant-class counts
are21,147,120,6. In every framing, each source retains only its true
auxiliary class and four equivalent wheel representations, including
the generating normalized chart/rate/steps. These are auxiliary trace
recoveries, not full cipher-key or plaintext recoveries.

The independent audit regenerates4144 source outputs through identity-
to-position updates and independently built input-equality components.
It uses powers of successor five-cycles for chart/clock testing and reuses
the separately hash-pinned independent raw-map/class enumerator. Neither
producer nor producer helper is imported. All5601 auxiliary-class/framing
decisions and4701 saved zero-step witnesses are replayed (3960 target,
741 controls). All115750 length-six auxiliary/pair category words across
all permitted step sets, clock rates and starting phases verify the gap
formula, inverse phase updates, unique known-state auxiliary decoding,
auxiliary no-doubles on consecutive auxiliary inputs, and equality-pattern
isomorphism. Pair-branch mechanics were checked separately in N635.

No statistical significance follows from these dependent candidate counts.
No plaintext, historical key, meaningful target decoding or solution is
claimed. More constant-rate/two-step chart searches within this scope
would repeat a complete finite test.

Commands:

```text
uv.exe run --no-project python -B experiments/pair_aux_clock/run.py
uv.exe run --no-project python -B experiments/pair_aux_clock/audit.py
```

Exact corpus, producer, plan and producer-dependency hashes are recorded
in result.json, as are source/input/key hashes. Receipt SHA256:
36c01acf999bc56116eaf2bf8b60fecc0d01066d545ec80a57bf3943f04d4405.
Independent audit SHA256:
ae7c8e790a25906122a0bb172545d42b437dd883c34454225cb654a91a56dd74.
The reused independent-audit hashes are recorded in audit.json.
