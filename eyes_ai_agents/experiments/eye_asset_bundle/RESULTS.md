# N196: exact Eye-named asset is a single-frame sprite

The previously observed binary path `data/particles/eye.xml` resolves in the
current installed data.wak to a323-byte sprite declaration referencing the
124-byte `data/particles/eye.png`. The PNG is11x11 pixels. XML declares one
frame named `explosion`, offsets5.5/5.5, wait.02 and looping. It supplies no
five-direction animation table, alphabet, key or plaintext. Its connection to
the wall Eyes renderer itself remains UNPROVED; a filename alone is not enough.

The exact case-sensitive path has ZERO literal matches across all5566 bundled
.lua/.xml/.csv/.txt payloads (11200144 bytes). This is only an exact-path text
scope. Constructed paths, differently named files, compiled callers and other
archive content are outside that test. Do not infer that the encoder is absent
from the archive/game, or extend N157's UNKNOWN binary mapping to an exclusion.

Budget stayed at the exact anchor, its one attribute PNG reference and the
declared literal-reference scan; zero missing/capped/truncated selected files.
Independent second index walk/direct slices checks all14745 entries and copied
bytes, XML attributes, PNG dimensions and source/code/input hashes. Both producer
and checker exit0. PNG was visually inspected as an eye-shaped outline; that
appearance adds no construction/creator-intent evidence.

WAK SHA256c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3,
current installed assets, not authenticated historical author source. No game/
Lua/DLL code executed, install/settings writes, network, key fit or actual
model feasibility test. Sole corpus data/corpus.json/full1036 remains unchanged,
SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Cipher coordinates remain zero-based/header-inclusive/half-open; no split or
suffix selection here. Key, plaintext, language and solution remain unknown.

```
uv run --no-project python -X utf8 -B experiments/eye_asset_bundle/run.py
uv run --no-project python -X utf8 -B experiments/eye_asset_bundle/check.py
```
