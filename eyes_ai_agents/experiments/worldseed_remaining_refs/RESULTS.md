# N778: Remaining 34 References to Global 0x1205004 and Callers of 0xb0a590

## Summary
Bounded static PE/byte audit of the local installed `noita.exe` (SHA256 `808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd`; read-only, no game execution, not an authenticated pristine historical build) closing the remaining `N758` binary items:

1. **Remaining 34 executable references to `global 0x1205004`:**
   - Re-verified all 50 literal executable occurrences match `N758`, cached all 34 remaining `[-64, +68)` byte slices (`cache/global_*.bin`), and scanned `[-256, +256)` byte windows around each reference.
   - Four windows contain direct `E8` calls to `0x44d070` (`0x86b9b9`, `0x86ba70`, `0x879993`, `0x87a9a1`), consistent with standard world-seed PRNG calls.
   - **Zero** windows contain calls to `0x61fe80`, `0x61ed60`, or `0xb0a590`, **zero** contain `0x0e4bc7e0`, and **zero** yield eye-glyph/trigram string references (`eye_keyword_string_hits = []`). Observed `.rdata` string pointers include `ProceduralTerrain - worldseed:`, `ProceduralTerrain::Init(`, `new worldseed gen:`, `BiomeMaterials::InsertCeilingPlant(...)`, `ConfigParallaxBackground`, `SessionNumbersGetValue`, and `SpawnStash` (plus unaligned 4-byte tail hits such as `kieli` at `0x100e981` and `ctory is` / `tory is`).

2. **All literal occurrences of `0x0e4bc7e0` and callers of `0xb0a590`:**
   - `0x0e4bc7e0` occurs **once** in the entire 15.4 MB executable (file offset `2224941`, VA `0x61ff2d` inside `0x61fe80`).
   - `0xb0a590` has **one** direct `E8` call (`file_offset = 7379297`, VA `0xb0a561`, `e8 2a 00 00 00`) and **zero** literal 32-bit pointer references.

## Scope and Limitations
- Static literal/rel32 byte scan only; does not rule out indirect/computed calls or uninspected assets, and does not authenticate historical game builds.
- Closes the `N758` `0x1205004` world-seed global and `0x0e4bc7e0` local-binary trail: `0x1205004` is the general world-seed global reused by placement (`0x61fe80`), not an Eyes cipher key.

## Verification
- Independent checker (`check.py`, without importing `run.py`): reparses PE sections, verifies all 50 `0x1205004` executable hits, verifies all 34 cached slice hashes, and independently scans all `0x0e4bc7e0` and direct `E8`/`E9` `0xb0a590` references.
- Commands:
  - `uv run --no-project python -B experiments/worldseed_remaining_refs/run.py`
  - `uv run --no-project python -B experiments/worldseed_remaining_refs/check.py`
