# Result: common hidden 83-cycle fails in the stated windows

**Not a solution. No plaintext or historical key is recovered.**

Commands (from the repository root):

```text
uv run --no-project python -B experiments/cyclic_relabeling/run.py
uv run --no-project python -B experiments/cyclic_relabeling/check_certificate.py
```

The full validated 1,036-symbol corpus was loaded. Three previously inspected
window relations were used; see PROTOCOL.md for the precise restriction and
retrospective split. The training equations alone force q(3)=q(4), impossible
for a bijection. The full-window diagnostic independently forces q(0)=q(3).
Both certificates are exact linear combinations over Z/83Z. The separate
checker reads the actual source coordinates, checks every term and sum, and
rejects a deliberately altered coefficient. It does not import the solver.

| Check | Result |
|---|---|
| Small-field exhaustive oracle | 32 planted compatible; 32 arbitrary excluded, with exhaustive corroboration |
| Dense synthetic key recovery | 16/16 recovered up to affine gauge; all frozen suffix predictions pass |
| Sparse overlapping-window plants | 16/16 UNKNOWN; no false algebraic exclusion |
| Global label-permutation invariance | Same rank and exclusion result |
| Per-panel specificity controls | 32/32 full-window exclusions |
| Real training / full equations | 56 / 83 unique equations; ranks 56 / 71 |
| Real frozen prediction | Not available: training is already excluded |

The specificity controls also fail, so this is **not** a distinctive positive
signal or significance result. Sparse sampling is demonstrably weak and must
not be used to turn UNKNOWN into exclusion. The real exclusion instead has a
direct algebraic proof.

Exact artifact hashes and certificates are in results/cyclic_relabeling.json.
Its SHA-256 after the run is
`7120dc549f62952c65a0b99a1b6b958dd02627c03ad74ab942af77c98daf9310`.
Training certificate: `5f39557179827d6fdbce658d45f3d834afab65ef1393f2ee7f26fc7d6e514e6e`.
Full certificate: `75de0c35136c8ebb4847f0b28a83aa582558248225431e91d772fceedcc6ed1a`.

Scope: a single common 83-cycle acting by a constant power on each of the three
specified relations. This does not exclude noncyclic affine actions, changing
schedules, independent relabelings, other permutation cycle structures, or a
complete cipher that does not imply these window relations. The apparent
seam in another overlapping E4/E5 window was not used.

Next discriminating question: can observed partial compositions directly
contradict a common conjugated affine group without fitting a hidden numeric
labeling? A two-point agreement / third-point disagreement certificate would
answer that more general question while avoiding identity-filled paths.
