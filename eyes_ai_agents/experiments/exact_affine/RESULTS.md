# Capability gate failed; no real-data affine exclusion attempted

The frozen exact-slope solver matches all 64 p=5 exhaustive oracle cases and
recovers all four dense p=83 plants with frozen suffix predictions. It recovers
the first sparse overlapping-window plant, but the second returns UNKNOWN
after its 1,000,000 complete-free-assignment budget. The run stops at the gate:
no real ciphertext fit or matched-control search is performed.

The failed sparse plant has 75 active labels and five disconnected components.
Only 10 cycle equations constrain them. Naive Cartesian enumeration of free
root variables wastes its budget on assignments already causing label
collisions in an earlier component. This diagnosis concerns solver capability;
it does not change the model, budget, result, or calibration gate after the run.

The independent checker regenerates the exact synthetic inputs and keys,
verifies their hashes, replays all returned keys, and verifies the known planted
key for the UNKNOWN case. It confirms that the result contains no real fit.

```text
uv run --no-project --with numpy python -B experiments/exact_affine/run.py
uv run --no-project --with numpy python -B experiments/exact_affine/check.py
```

Artifacts:

- results/exact_affine.json SHA-256:
  `33adc25a84896eb0bc802eb4ca6b7e4ec79344448bfb21f2c1c9134de176bf79`
- results/exact_affine_audit.json SHA-256:
  `4849d980dd9d1e87851c77d4adf6badc3c9c2f36282fb57835994b3c32626f6f`

The appropriate next solver experiment is exact early collision pruning of
partial assignments, preserving these results as a failed gate. It requires a
new protocol and additional synthetic cases. The real common-affine model
remains UNKNOWN; no cipher family, plaintext, or key has been established.
