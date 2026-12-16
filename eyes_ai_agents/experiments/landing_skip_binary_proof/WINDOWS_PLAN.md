# Correct Windows proof input mode

The archived binary check stopped exactly at the first 0x1A
byte. The checked-in verifier source opens the proof in text
mode twice. Build the byte-pinned source with those two opens
changed from r to rb, and no algorithm change. Preflight using
a valid binary proof containing 0x1A and compare rejection of
a truncated proof. Then read the same archived full binary
proof in deletion-aware RUP-only mode with the same 240-second
internal and 260-second external checker guards. Preserve the
failed original checker run and the same formula/proof hashes.

The initial rebuild failed because the Windows headers lack
getc_unlocked. Compile with getc as the byte-reader substitute.
This changes file I/O only.
