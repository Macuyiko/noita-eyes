# Opposite common-read-position cycle: conditional contradiction

The opposite orientation to N637 also fails, under the four selected
corrected repeated-input-word hypotheses and unchanged-card auxiliary steps.
This is not an exclusion of the two-varying-read-position construction,
auxiliary steps that rearrange cards, arbitrary pair ciphers, or XGAK.

## Model and certificate

Thirteen distinct cards, an arbitrary shared bijective chart from their78
unordered identity pairs to78 eyes, and five separate auxiliary eyes:

```text
emit pair_label[{state[1],state[j]}]        # j in2..12
state[0],state[1],state[j] = state[j],state[0],state[1]
```

Auxiliary outputs can use a hidden state and permute within their five-label
class, but their steps leave the thirteen cards unchanged. Initial states
can differ by panel. No plaintext alphabet cap or numeric pair chart is used.

After deleting auxiliary steps, let a_t be the common-position card before
pair step t. Its output is {a_t,a_(t+2)}. Thus pair outputs two pair steps
apart share a card. Each unordered pair has only22 distinct other pairs
sharing a card. Equal lag-two outputs are allowed and are ignored as loops.

The four corrected input-word hypotheses are:

| Source raw window | Target raw window | Applied input offsets |
|---|---|---|
| E2[39:71) | E2[74:106) |1..31|
| E4[57:90) | E5[58:91) |1..32|
| E4[68:102) | W4[71:105) |1..33|
| E1[33:50) | W1[33:50) |1..16|

The first cell is excluded from each input alignment. These are plaintext
hypotheses, not deductions from ciphertext isomorphism. They require the
auxiliary class to be invariant under the observed relative maps. Their
component graph has sizes68,2, and thirteen singletons, giving1573 possible
five-label classes, including classes not fixed pointwise.

All1573 choices have a nonauxiliary eye with at least23 distinct lag-two
neighbors, at each raw payload offset0,1,2. Each rejection saves23 raw
three-event witnesses. The independent audit verifies all108537 witnesses,
complete auxiliary-choice coverage, and actual rejection-eye degrees.
Positions are zero-based, header-inclusive, and intervals half-open.
All1036 corpus symbols are retained; named payload offsets are separate
framing hypotheses. All target data was previously exposed.

## Recovery checks and limitations

Four fresh physical sources638000..638003 use random charts, independent
panel starts, and inputs copied at the four hypothesis windows. Two sources
use static auxiliaries; two use a cyclic five-state auxiliary readout.
All sources use the same100000-choice budget and all three framings.
Candidate counts are41128,5039,8557,504. Each source has exactly one
necessary-degree survivor: its generating auxiliary class. This recovers
the auxiliary class on those sources only, not the pair chart or cipher key.

An independent implementation regenerates4144 source outputs using
identity-to-position updates and independently reproduces all165684
source candidate/framing decisions. It imports neither producer nor helper.
All4356 three-input words for card counts3..13 satisfy the overlap rule;
440 have identical lag-two outputs. No conditioning removed these cases.
No solver UNKNOWN or budget cap occurred. No statistical significance,
language, plaintext, or historical construction is claimed.

The conclusion depends materially on the repeated-word hypotheses and
unchanged-card auxiliary rule; N637's other orientation required neither
the repeated-word hypotheses nor that auxiliary restriction. No cumulative
claim that both orientations fail under the weaker N637 assumptions is made.

Commands:

```text
uv.exe run --no-project python -B experiments/pivot_inverse_lag/run.py
uv.exe run --no-project python -B experiments/pivot_inverse_lag/audit.py
```

Exact corpus, plan, producer and helper hashes are recorded in result.json.
Source, input and key hashes are recorded per source. Receipt SHA256:
e47f76ae5afbe660354af0b0e1565ae71091b73766f91603ed1c2ceb316ac8e9.
Independent audit SHA256:
492625012e1838d3a823062a3d7f3389feff3ea83b7a545ffe7491c64d10ff7c.
The independently checked audit receipt is audit.json.
