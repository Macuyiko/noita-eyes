# Frozen packet recipe with affine initial deck: no training key

**This is not a solution or a general deck-cipher exclusion.**

All eight synthetic plants recover their exact initial key, decode every
frozen suffix rank correctly, and independently re-encode all cells. Both
implementations check all 83 packet permutations and the emitted-card-to-last
invariant. The complete canonical 1,036-symbol corpus was loaded and validated.

The real fit examines all 6,806 affine initial decks. Every candidate violates
the frozen rank cap 0..41 within E1[0:14]. No training key survives, so no real
frozen suffix prediction is available. All 32 global label-permutation controls
also fail; these preserve ALL ciphertext equality/copy structure up to global
renaming and supply no distinctive positive mechanism signal. The affine global
relabeling invariance check passes.

The independent checker imports no experiment or corpus-helper code. It tracks
actual ordered card lists, finds observed ranks by list search, and reverses
actual packets rather than updating inverse-position tables. It exhaustively
reproduces all rejection transcript hashes and coordinate counts, every
synthetic unique-key recovery, real exclusion, affine invariance and all 32
controls.

```text
uv run --no-project python -B experiments/recursive_packets/run.py
uv run --no-project python -B experiments/recursive_packets/check.py
```

SHA-256:

- results/recursive_packets.json:
  `96520615d225d0a388028711ead336b8b72bc6d217aedd592ba6e284031828dc`
- results/recursive_packets_audit.json:
  `0159a60d9b7c54dd2b3a432a78fb67ce427f42d85a25a1bfb878db7a77313098`

Scope: ONLY the published increasing-width/reversed-packet recipe, emission
before shuffle, all symbols including headers, plaintext ranks 0..41, and an
affine-initialized 83-label deck shared by panels. Arbitrary keyed decks, larger
alphabets, different shuffle laws, timing, or actual Noita plaintext remain
unsettled. The public practice recipe is not an authenticated Eye mechanism.
No post-hoc initial-key expansion or alphabet change is counted as success.
