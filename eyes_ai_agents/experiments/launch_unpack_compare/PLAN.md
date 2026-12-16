# Launch unpack comparison

Use only the manifest-bound launch prefix and current release from
N524. Locate the launch constructor by its already verified E1 store
and the unique N115-style prologue within 128 bytes. Disassemble to
the first return within 8192 bytes. Compare to the existing current
listing, masking direct CALL displacement fields and encoded absolute
addresses only. Report every remaining difference. Follow only the two
current N379 divide callsites by aligned instruction index, then
compare the callee through its first return within 512 bytes.
Verify both executable hashes and 1,036 corpus length. Negative
control changes an ordinary immediate byte. No executable is run.
