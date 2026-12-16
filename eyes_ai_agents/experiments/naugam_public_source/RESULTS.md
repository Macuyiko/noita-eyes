# A public source lead, but not the requested fixed-distance CNF encoder

N831 is a source identification audit, not an unknown-key recovery experiment.
The public [naugam/eyeresearch repository](https://github.com/naugam/eyeresearch/tree/22e3e18b24a3cca8ed100610876123708da727ea)
contains related deck-cipher work. Matching the GitHub account to the Discord
author is plausible, not independently authenticated.

The pinned tree has 19 blobs. We inspected these three implementations; the
other files were inventoried only:

- `fast.py`: Numba bitset propagation. Both decks start as identity. For each
  observed card, branch over its possible positions and swap with one of three
  **fixed anchors**, then rotate left. The branches are merged as card/slot
  possibilities. This is not recovery of an arbitrary starting deck and does
  not implement swap(i, i+D).
- `bdd.py`: CUDD BDD conditions over two Boolean variables per position, selecting
  among three fixed anchors. Again starts with identity decks. It tests
  same-position hypotheses on supplied pairs of snippets. It is not a CNF
  fixed-distance starting-deck encoder. We have not validated its implementation
  or its printed success claims.
- `new_metrics/cipher.py`: an encryption/variant generator, beginning with an
  identity deck. Its active variant generator selects start-relative reads,
  an individual fixed-start pivot, swap, and left rotation by one, with different
  surjection specifications. The file contains additional inactive variant
  helpers. It is not the missing CNF implementation.

Consequently these files do not yet provide an encoding improvement to transplant
into N825/N826. No conclusion follows about unpublished code, other repositories,
or whether the community's more recent symbolic solver can solve our instance.
The useful external input would be the actual fixed-distance CNF encoder or a
worked benchmark with its exact constraints and prefix lengths.

No source ciphertext arrays were executed or substituted for data/corpus.json.
No new cipher/key/plaintext/language, exclusion, statistical signal or recovery
is claimed. No substantial search was run. The snapshot checker verifies Git
blob IDs against the untruncated pinned tree, parses the three Python files
without importing them, checks the cited structural distinctions, and confirms
the corpus hash. This establishes source integrity and the limited code reading,
not upstream algorithm correctness. Commands:

```text
uv.exe run --no-project python -B experiments/naugam_public_source/check.py
uv.exe run --no-project python -B verify.py
```
