# N23 — mixed-alphabet autokey: recovery capability failed

**All eight synthetic recovery gates failed. No mode was admitted, and no
Noita or matched-control fit was performed. The mixed-alphabet cipher and
languages remain UNKNOWN, not excluded.**

## Frozen cipher and recovery method

The Analytical Overview's discussion of mixed alphabets and ciphertext autokey
motivates one shared unknown permutation q of the83raw labels, followed by a
shared unknown character map F:

```text
d_i = (q(c_i)-q(c_(i-1)))mod83, with previous raw label0 at panel reset
plaintext_i = F(d_i)
```

q(0)=0,q(1)=1 is an affine gauge, not an assertion about the original cipher
alphabet. Nonzero differences naturally prevent ciphertext doubles. An arbitrary
q before differencing is not the same as adding a letter map after N17's
logarithm; the latter would still only reparametrize N07. N01's conditional
three-window rejection remains unchanged; no plaintext equality is imposed here.
The classical source is not authenticated Noita construction evidence.

The new optimizer uses8parallel-tempering replicas at temperatures
[0.5,1,2,4,8,16,32,64],2,000rounds of1,000proposals each per replica:
16million proposals per fit. Sixty percent propose character-map mutations;
forty percent swap two unfixed qcoordinates. Exact local updates affect only
cells whose current/previous raw labels changed, with dynamic code buckets,
character counts and quadgram caches. Neighboring-temperature exchanges use
the frozen Metropolis rule. Replicas are **not independent restarts**.

N06's pinned language resources, four EN/FI space/letter alphabets and
Markov-plus-monogram-KL objective are unchanged. Both resource passages per
mode, offsets9,000/11,000 in reserved70–80%bands, were full-length preflighted.
Fresh random q/carrier keys use all82nonzero codes and all83raw labels. Every
plant contains the canonical nine lengths totaling1,036characters. Modes can
share underlying words; these are not independent source replications.

Fit only the first floor(2*n/3)cells per panel:688training characters. Freeze
the highest recomputed training-score temperature-best key before deriving or
scoring348suffix characters. No suffix enters search. All Noita data were
previously exposed, although they were not fitted in this stage. Coordinates
are zero-based, header-inclusive, half-open; no first symbol was removed.

## Gate results

Both plants per mode had to reach at least90%training AND suffix accuracy,
beat constants on both splits, and complete all rounds before independent
admission to any target/control fitting.

| Mode | Plant | Training accuracy | Frozen suffix accuracy | Gate |
|---|---:|---:|---:|---|
| English + space | 0 | 6.25% | 7.47% | fail |
| English + space | 1 | 12.21% | 10.63% | fail |
| English letters | 0 | 8.72% | 7.18% | fail |
| English letters | 1 | 8.14% | 5.17% | fail |
| Finnish + space | 0 | 9.01% | 8.62% | fail |
| Finnish + space | 1 | 7.41% | 8.62% | fail |
| Finnish letters | 0 | 7.41% | 10.92% | fail |
| Finnish letters | 1 | 9.45% | 8.62% | fail |

All eight source/carrier plants were available on their first frozen draw.
All eight fits finished2,000rounds: **128million recorded proposals** total,
without timeouts. No offsets, seeds, temperature ladder, proposal mix, budget,
objective, alphabet or plant were replaced or retuned after evaluation.

No target q, character map, real frozen text or control comparison exists.
Stage2 was conditional on independently passed gates; none passed, so that
stage was correctly not executed. There is no justification to run this failed
solver on Noita and interpret incidental language fragments as evidence.

## Preregistered no-refit diagnosis

The known true full keys score better than the frozen selected keys in **all
eight** plants on both splits:

- Training true-key advantage:348.44–1,084.81nats.
- Suffix true-key advantage:697.95–1,258.81nats.

These scores were evaluated only after selecting each candidate; no oracle
key was supplied to optimization or used as a replacement. This supports a
search limitation rather than showing that this objective prefers these wrong
keys to the truth. It does not prove that the objective always suffices or that
a modified search would recover a key.

The measured tempering ladder also has an exchange bottleneck: across all
eight fits, the temperature4-to8boundary accepts **0 of8,000attempts**. This
is a descriptive mixing diagnosis, not an excuse to enlarge/tune the evaluated
run. Other exchanges occur; no general claim that parallel tempering cannot
work is made. Further seed/temperature variants are not a successful
reinterpretation of this experiment.

## Verification and invariance clarification

Pre-fit checks pass1,024mixed accepted/rejected proposals with complete
bucket/count/code/gauge/cache/best-key recomputation,32full-sized independent
coordinate forward/inverse/gauge checks, exact exchange-ratio checks and all
eight source/plant replays. No Noita key fitting occurs in these tests.

The independent checker imports no optimizer. It physically rotates a cyclic
wheel to decode/invert rather than subtract qcoordinates, regenerates every
resource passage/q/carrier, and verifies **all64temperature-best q/Fkey
records**, selected keys, scalar scores, constants, seeds, proposal/exchange
budgets, frozen text, accuracy, oracle diagnostics and gate decisions. All
checks pass. It checks recorded budgets and frozen candidates, not an exhaustive
replay or global-optimality proof of all128million search states.

`GAUGE.md` corrects an overbroad shorthand in the original protocol: exact
GLOBAL raw-label-renaming invariance requires the permutation to fix reset
label0. Nonfixing permutations can change the first decoded character of each
panel; body equivalence alone is not full invariance. The checker verifies
reset-fixing invariance on all eight planted keys. No global-renaming null was
fitted, and the planned non-global N18controls, cipher reset, score, search and
admission rules were unchanged. Original protocol/run/engine/result hashes
remain preserved; this is a separately documented scope correction.

Nominal q/Fkey cost is log2(81!)+83log2(L):791.30–808.44bits for these modes,
before source/model/selection/carrier costs. Key capacity or exact replay is
not historical evidence. Character accuracy alone would not establish an
entire unique q/Fkey, even had a plant passed.

## Reproduce and evidence

```text
uv run --no-project --with numba python -B experiments/mixed_autokey/test_engine.py
uv run --no-project --with numba python -B experiments/mixed_autokey/run.py
uv run --no-project --with numpy python -B experiments/mixed_autokey/check.py
uv run --no-project python -B verify.py
```

- Original results SHA-256:
  `5e8d766f9d494ece26455ce7122b340c052a30baf153674674d09222246b04dd`.
- Independent gate audit SHA-256:
  `e37fede0a6e72edca2ea0c8a89618f822f866db171f36e0a4528a01d7e45fd6b`.

The report pins full canonical input, resources, model, protocol, code and
planted/selected key hashes. It remains unchanged after evaluation, including
its pending-audit status string; the separate audit records completion.
`data/corpus.json` remains the sole analysis corpus, all1,036symbols intact.
No historical mechanism/key, meaningful full-corpus plaintext or independently
distinguishing solution replay has been recovered. The full solving goal is
unfinished, not replaced by a calibration exercise or declared blocked.
