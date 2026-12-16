# N655: repeated words did not clear the recovery gate

**Unsolved. UNKNOWN; no actual Eyes fit was attempted.**

The fresh655000 control returned no chart in612.275 seconds total,
611.238 native seconds against a600-second nominal budget. It used16 workers,
seed655, no hints and first-solution stopping:1,340,338 branches,693 conflicts.
The validated model has40,895 variables and103,065 constraints. Native timing
includes the observed shutdown overrun; UNKNOWN is not a mechanism exclusion.

This materially changes N654 by assuming three repeated input words and
adding their consequences directly to the physical histories. In global,
zero-based, header-inclusive, half-open coordinates the hypotheses are:

- E2[39:71)~E2[74:106), tying only offsets1..31.
- E4[57:90)~E5[58:91), tying only offsets1..32.
- E4[68:102)~W4[71:105), tying only offsets1..33.

These96 equalities are plaintext hypotheses, not ciphertext facts. The entry
outputs are not tied inputs. No additional stutter or Caboose policies are used.
One relative13-card permutation per word links99 pairs of post-output states
(1,287 card-position equalities), plus redundant endpoint-image constraints.
Equal input words apply the same position permutations, so the relative card
permutation stays fixed. This adds propagation without adding a new assumption.
The remaining model is an arbitrary83-eye chart,78 unordered card pairs,
5 static auxiliaries, common initial deck, forward fixed-pivot three-cycle,
and at most37 inputs with N653's safe head-name symmetry cuts.

The control copies exactly these words through input-position equivalence
classes, producing940 independent classes across1036 cells. It forbids adjacent
identical auxiliary inputs and has no adjacent ciphertext doubles. Training
E1,W1,E2,E4,W4,E5 contains673 cells, all83 output symbols and all37 planted
inputs. Reserve W2,E3,W3 contains363 cells. Source generation is frozen,
uses32 random pair heads and all5 auxiliaries, and does not resample.

The planned metric freezes the first chart, then freezes a training-only
bijective input-name alignment before checking reserve recovery and the full
physical/support bound. No chart was found, so that stage was never reached.
No source truth, known chart or normal form was supplied to the solver. The
known normal form is independently physically valid; this is feasibility
evidence, not blind recovery. All target data were previously exposed.

Independent audit PASS:

- Twelve tiny oracle cases: eight positive, four negative;84,399 chart
  candidates independently enumerated using input equalities alone.
- All1036 source cells independently regenerated using graph traversal rather
  than the producer's union-find, then replayed with card-position updates.
- Known normalized chart checked against every source input and1,287 relative
  card-position relations;224 relations also checked on native tiny witnesses.
- Auxiliary handling, endpoint images, symmetry condition, hashes and the
  stopped admission gate checked. No large native completeness proof claimed.

As an additional model-conditional audit invariant, the relative card
permutations are even: three-cycles and identities preserve deck parity, and
panels share an initial deck. This was checked physically, not added as a new
constraint or used to alter the running trial. It supplies no target deduction.

The result does not establish that the word hypotheses are false, that the
card mechanism is impossible, or that longer runtime cannot help. It shows
that this explicit-word formulation still failed its fresh recovery gate at
the registered budget. An unchanged seed/budget retry is not warranted by this
record. Further work needs a different inference method or separately justified
structural restriction, not another arbitrary compatible witness.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/pivot_word_transport/run.py
uv.exe run --no-project python -B experiments/pivot_word_transport/audit.py
```

Receipt SHA256:
1413aa9821dc7edb033079e361a4c8179ac9e7b2d1bd2519eeabd7de8da9edd5.
Independent audit SHA256:
03bae1101014c9934568d62b2fa49ae8b13d2a66cefedfdc124d9bda87d44a4a.
Exact corpus/source/input/key/model/code/plan hashes are in the JSON artifacts.
