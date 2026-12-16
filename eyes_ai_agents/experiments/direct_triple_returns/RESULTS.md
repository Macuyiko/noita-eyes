# Short-return domains do not strengthen the trimmed word policy

N822 is a key-independent necessary test for the DIRECT nine-card rule, not
Naugam's 83-card swap-and-rotate cipher or the moving-triple-blank model.
No cipher key, plaintext, language or family exclusion is obtained.

Track the positions of the three cards behind a ciphertext label A after its
previous occurrence. They start in positions 012. Each intervening output
stable-collects another three-card set; selecting either the collector or A is
forbidden because that would create a ciphertext double or an earlier return.
The marked positions when A next appears are its required input head.

Exact finite enumeration gives:

| Occurrence distance | Possible return heads |
|---|---:|
| 1 | 0 legal heads; adjacent doubles are forbidden |
| 2 | 3 |
| 3 | 26 |
| 4 | 77 |
| 5 and above | all 83 |

The three distance-two heads are **013, 034, 345**, and each belongs to every
legal return-gap domain. Consequently, intersections of these domains alone
cannot refute any input-equality class on no-double ciphertext. This is a
limitation of the relaxation: choosing the same head everywhere is not claimed
to physically encode the corpus or satisfy all chart/history constraints.
Earlier occurrences of a label, other label identities, and a shared fixed
chart can impose information that this single-mark abstraction discards.

The full Eyes corpus has 5 distance-two, 9 distance-three and 26 distance-four
consecutive-occurrence pairs. Both raw0 framings give 40 restricted cells.
Common-reset literal-prefix ties plus the full trimmed H1/H3/H5/S policy yield:

| First cell treatment | Cells | Equality classes | Empty classes | Cells sharpened by equalities |
|---|---:|---:|---:|---:|
| encrypted | 1036 | 929 | 0 | 0 |
| external | 1027 | 811 | 0 | 0 |

These input equalities remain hypotheses. No H2, alphabet cap, numeric chart,
language, unknown-key fit or held-out forecast is used. All data and word
policies were previously exposed; no statistical significance is claimed.
This result does not say the policies are jointly physically realizable.

Both exposed N821 physical source examples pass the identical screen. The
independent audit physically replays all 2063 source cells, reconstructs all
target/source equality components with graph traversal, and matches every saved
domain. A separate bit-position implementation reproduces all 84-state
transitions and the reachability fixed point. A five-card/two-selection oracle
enumerates all 120 initial orders and 552960 legal four-step words; all physical
marked positions agree. The adjacent-double negative is rejected. No pair of
legal return domains is disjoint, so the proposed disjoint-domain diagnostic
has no instance; it is not reported as a successful negative control.

Producer 0.076 seconds; independent audit 1.381 seconds, PASS. Commands:

```text
uv.exe run --no-project python -B experiments/direct_triple_returns/run.py
uv.exe run --no-project python -B experiments/direct_triple_returns/check.py
```

Full input/code/source/key hashes are in result.json and audit.json. Sole actual
corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw word windows are zero-based, header-inclusive and half-open; result return
positions are payload indices, converted to raw by adding the external flag.

Next inference needs joint chart/history constraints or an independently useful
recovery method. A gap-only equality screen is not a route around the arbitrary
chart recovery failure of N820/N821.
