# N17 — fixed primitive-power difference screen: no recovered plaintext

**No coherent plaintext recovered. One frozen hypothesis beats every matched
control on suffix score, but its output is plainly incoherent. That does not
meet the protocol's conjunctive plaintext requirement or solve the puzzle.**

## Fixed model and source boundary

The author-attributed "Why83?" note explicitly speculates about primitive-root
powers of nonzero ciphertext differences and roughly three repeated alphabets.
It does not supply authenticated developer construction evidence or a key.
Its original export/receipt is cached; source SHA-256:
`5ee4af70fa3e715734fd68514d91225c9214d6c582f20917cde67e0989202a1e`.
No redistribution license was established; review permissions before sharing.

This experiment fixes the narrow construction

```text
character = A[((log_g((current-previous) mod83)+k) mod82) modL]
```

for all 40 primitive roots and 82 rotations, with no fitted letter mapping.
Four frozen English/Finnish alphabets and two header policies give eight
hypotheses. Each fit exhausts the same 3,280 keys, selecting by training score
only before suffix evaluation. h0 uses previous=0 for the first symbol;
h1 proposes a transmitted IV and decodes the body only.

EQUIVALENCE.md proves that a discrete logarithm followed by an *arbitrary*
homophonic map would merely reparametrize N07's delta83 family. N17's fixed
repeated alphabet is a smaller key-restricted subclass, not another flexible
logarithm/letter-map fit. The offset rotates modulo82 before folding moduloL.

## Recovery and target outcomes

All 16 fresh planted fits recover **100% of training and frozen-suffix
characters**, beat constants, and permit the prespecified target/control fits.
The passages were preflighted in the reserved70–80% source band at offsets
3,000/6,000. Header policies reuse those passage starts with different keys/
carriers and lengths; these are not 16 independent language-source replications.

| Mode | Header | Frozen root g | Rotation k | Controls with worse suffix score |
|---|---|---:|---:|---:|
| en_space | h0 |53 |62 |31/32 |
| en_space | h1 |53 |62 |32/32 |
| en_letters | h0 |15 |70 |16/32 |
| en_letters | h1 |15 |70 |17/32 |
| fi_space | h0 |52 |77 |9/32 |
| fi_space | h1 |52 |77 |7/32 |
| fi_letters | h0 |34 |67 |1/32 |
| fi_letters | h1 |19 |39 |22/32 |

No row's frozen full-panel output is coherent English or Finnish. For example,
the first-place en_space/h1 E1 output starts:

```text
rljberacawe  jeds h uduh ktlslywxjbod szzmaziverwlfmirxrpsr...
```

All nine complete outputs for every hypothesis are preserved. Do not turn
isolated word-like fragments into plaintext, substitute a different key using
the suffix, or append an arbitrary alphabet mixing step after seeing this.
The two en_space rows share the same key and are not independent replications.
Eight hypotheses and an already-exposed target were examined; the control ranks
are not discovery p-values. The score separation alone does not identify
exponentiation as the historical cipher.

## Controls and independent verification

Every one of the 32 global relabeling controls preserves **all** raw equality,
literal-copy and isomorph structure, lengths and no doubles. Fixing label0
also preserves the target's nonzero first differences under h0. Controls
disrupt the numeric structure the restricted construction uses. Each gets
the identical 3,280-key training selection and frozen suffix scoring.

Pre-fit checks pass all 60 tiny-field keys/scalar scores, all 40 power/log
bijections, fixed-folding rules, every source-length preflight and eight
full forward/inverse/coordinate-split examples.

The independent auditor imports no optimizer. It regenerates all plants with
repeated multiplication, builds language probabilities from scalar Counters,
scores every key with a separate batched implementation, and verifies **all
280 complete fits / 918,400 training keys**, complete ranking transcript hashes,
selected keys, source hashes, gate decisions, constants, frozen texts and
suffix scores. All checks pass. This is an experiment audit, not independent
validation of an actual Noita solution.

## Reproduce and limitations

```text
uv run --no-project python -B experiments/primitive_difference/prepare.py
uv run --no-project --with numba python -B experiments/primitive_difference/test_engine.py
uv run --no-project --with numba python -B experiments/primitive_difference/run.py
uv run --no-project --with numpy python -B experiments/primitive_difference/check.py
```

- results/primitive_difference.json SHA-256:
  `7885fe02bb7b4117d8e5f397441dee8815c93502c084213a2c20ecb09746da6e`.
- results/primitive_difference_audit.json SHA-256:
  `bc7c3fb6debb28c69ec952388f83e5fff1d2e8a073459810c7ac6eebf9dd049d`.

Exact source/input/code/protocol/model/key/map hashes and all seeds are retained.
All 1,036 canonical symbols are loaded. Coordinates remain zero-based,
header-inclusive, half-open. h0 trains on 688 symbols; h1 on 679 body symbols;
both evaluate 348 suffix symbols. The h1 decoded-source coordinate is full−1.
No h1 body-only output can establish the IV role independently merely by replay.

The key has log2(3,280) bits before alphabet/header/model/source-selection costs;
small key size alone proves nothing about meaningful or historical correctness.
Earlier N07/N08/N13/N14 outcomes remain unchanged. No cipher/language family is
excluded, and no new mechanism, historical key, plaintext or language is claimed.
The full solution goal remains unfinished.
