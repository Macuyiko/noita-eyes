# Launch depot contains the same Eye messages

Steam's separate depot download contains an oversized noita.exe.
Its first 11,377,664 bytes match the cached October 15, 2020
launch manifest 2326595580679356504. All eleven declared chunk
SHA-1 digests match, and the whole prefix SHA-1 independently
matches the named noita.exe record. The remaining 7,444,480
bytes are outside the launch file. No file was modified or run.

The launch prefix contains all nine Eye arrays. The bounded
raw-byte constructor replay extracted all 150 packed words.
Every word and boundary matches the current-build extraction,
and all 1,036 trigrams match the canonical corpus. Changing
one immediate in memory changed the corresponding decoded
constructor word. The current installed release also matches
its cached 2025 manifest at both file and chunk levels.

Thus the observed payload and packing already existed on
the launch date. The July 15 manifest does not verify the
constructor range against this local file. That gives no
result for the July build or for first appearance before
launch. The manifest files are local Steam cache records.
Chunk and file hashes were checked without independently
verifying the cached manifest signatures.

The first probe incorrectly expected all 150 words to pass a
32-byte proximity screen. The existing current control actually
gives 147, independently of exact constructor replay. The
original probe is retained as run_initial.py and the corrected
screen agrees with the existing reference. The exact result
comes from the constructor and manifest checks.
