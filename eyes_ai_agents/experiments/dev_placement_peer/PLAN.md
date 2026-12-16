# New N229 placement anchor in the development executable

Reason to reopen: N121's99-byte release rendering fingerprint had no development
match; that was UNKNOWN. N229 has since identified a different upstream caller
and the immediate XOR constant0x0e4bc7e0, loop bound9, and1000-placement-attempt
bound. This is independently motivated new source evidence, not a relaxed retry
of the old byte fingerprint or a claim that development code has a cipher tool.

Inputs read-only installed noita.exe SHA256
808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd,
noita_dev.exe SHA256
d2f7dbeff72b785bdadd068870343d2821cf4bd2f6c58125fe6a90a1b0900285.
Not authenticated pristine/historical builds. Sole analysis corpus remains
data/corpus.json all1036, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
No fitting/key/plaintext/language prediction. All target data already exposed.

Frozen finite acquisition: inventory all occurrences of the constant's four
little-endian bytes in both binaries, tagging section/executable status. First
four executable occurrences per image get the nearest55 8b ec prologue within
2048 preceding bytes; cache from there to8192 bytes after the occurrence, bounded
by section. No prologue -> UNKNOWN, no alternate entry. CFG budget4096 instructions
from the existing small current-workspace utility. Report all closure unknowns.
Need a reachable XOR instruction whose immediate is that constant, and reachable
CMP-immediate values9 and1000 to qualify a placement peer. All candidate counts
and failures retained; no retuning this gate after reading results.

One-hop callee gate: among peer DIRECT_CALL instructions require exactly one
whose immediately preceding instruction is CVTTSS2SI to ECX and which has a
CVTTSS2SI to EDX within128 preceding code bytes. Freeze before inspecting peers.
This matches the known release ABI coordinate call. If unique, cache exactly8192
bytes from its target (section bounded), with no recursive calls. Inspect its
bounded listing; reuse N115's existing fixed finite operand collector only if
its exact grammar applies. A collector failure is UNKNOWN, not no stored data.
No opcode/stack-slot/chain grammar adaptation in this pass. Record all calls;
no acquisition beyond this one callee per qualified caller.

Checks: replay six CFG fixtures and known release N229 bytes before peer use;
both images get the same bounded gate. Wrong constant and missing-bound
synthetic gate fixtures must fail, valid fixture pass. An independent raw-byte
checker redoes PE mappings/constant inventories, binds cached instruction bytes,
references, gate predicates and source/code/plan hashes. This is code-source
inspection; no random null or statistical significance claim. Byte match alone
does not prove function identity or runtime semantics. Source differences may
change code without changing behavior. Report UNKNOWN rather than absence.

All machine VAs/file offsets explicitly named. Cipher positions remain zero-based,
header-inclusive, half-open. No game/creator code or foreign scripts executed.
