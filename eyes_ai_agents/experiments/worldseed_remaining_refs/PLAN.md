# N778 Plan: Remaining 34 References to Global 0x1205004 and Callers of 0xb0a590

## Context and Motivation
`N758` (`experiments/placement_boundary_followup/`) traced `0xb0a590 -> 0x61fe80 -> 0x44d070` and inspected the first 16 of 50 executable references to `global 0x1205004` (world-seed placement global), leaving 34 executable references uninspected, as well as upstream callers of `0xb0a590` and any additional references to `0x0e4bc7e0`.

This bounded static PE/byte audit (`noita.exe` SHA256 `808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd`; read-only, no game execution) finishes that check cleanly:
1. Reconstruct all 50 literal occurrences of `0x1205004`, verify the first 16 match `N758`, and cache/inspect the **remaining 34 executable references** (`[-64, +68)` byte windows plus `[-256, +256)` context).
2. Extract all printable `.rdata`/`.data` ASCII string pointers referenced in each of those 34 `[-256, +256)` windows and check for any `E8`/`E9` calls to `0x61ed60`, `0x61fe80`, `0x44d070`, `0xb0a590`, or `0x0e4bc7e0` constants.
3. Scan all executable sections for direct `E8`/`E9` and 32-bit pointer references to `0xb0a590` (upstream caller of `0x61fe80`) and all byte occurrences of `0x0e4bc7e0` across the whole binary.

## Falsifier / Stop Rules
- Pure static PE/byte inventory; no cipher fitting, key search, or corpus modification.
- Local installed executable is not an authenticated pristine historical build (`N114`, `N115`).
- Absence of direct `E8`/`E9`/pointer hits does not prove absence of indirect/computed calls; unaligned byte windows are context clues, not formal decompilation.
- Budget: `< 15` seconds.
