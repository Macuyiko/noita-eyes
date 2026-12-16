# N758: upstream side dispatch and world-seed placement context

The bounded follow-up finds two direct calls to0x61fe80from one reached caller
entry0xb0a590. Calls at0xb0a72a/0xb0a7d3pass ECX=-1/+1. They are guarded by
bytes0x120740e/0x120740d and set the respective byte to1after the call. The
same inspected context references literal`west `and`$biome_east`. Together
with N229's even/odd panel selection, this supports the world-side interpretation
of the parameter. It does not reveal a new reading order or authoring cipher.

The previously uninspected0x44d070has33reached instructions, no calls or unresolved
CFG edges. It compares its supplied double against2147483647, halves it when
not below that threshold, truncates, and uses16807and2147483647in signed-integer
arithmetic/correction before storing a double back through the supplied pointer.
This is consistent with initialization/stepping of the Park–Miller-style state
already seen in placement. No glyph buffer or panel index is read in this helper.
The static review is not a bit-exact floating-point/runtime proof.

The placement input global0x1205004has50literal address occurrences in executable
sections. The fixed first16contexts include reads/writes, a zeroing store, and
use beside`$menupause_worldseed`and`$log_worldseed`. Those are evidence for a
world-seed role, rather than an Eyes authoring key. They do not establish every
initialization path;34contexts and indirect/computed references remain uninspected.
Unaligned +/-64byte linear contexts are not independently established function
entry decodes. String associations are supporting context, not formal semantics.

The raw literal pointer inventories for0x61fe80and0x61ed60are both empty. That
does not exclude indirect/vtable/computed references. The two direct-call paths
are reached from the bounded caller entry; no recursive caller/callee search or
game/save/DLLexecution was performed. All acquired graphs close without unknown
instructions, outside edges or pending caps.

An explicit post-listing/pre-data addendum reads only two referenced doubles
and five ASCII operands. Independent checking reparses PE mapping, repeats the
whole executable rel32and literal-reference inventory, verifies705instruction
records(including duplicatedcallerlistings), exact +/-1/guard/PRNGoperand pins,
all cachebytes, and the selected scalar/string bytes. Audit PASS. Ordinaryx86
decoding and interprocedural semantics are not independently proved.

The source remains the pinned local installed noita.exe SHA256
808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd;
it is not authenticated historical source. MachineVAs/fileoffsets are explicit.
The sole1036symbol corpus remains unchanged/hash-bound. No cipher,key,plaintext
or language is established.

## A proposed older binary lead was already resolved

The review suggested reopening N121/N122's eye-themed string callees. The ledger
already contains later N148–N150closing their save-code role:0x576780copies the
two string fields, and the buffer path is statically identified as AES128CTR,
using the16byte prefixes`SecretsOfTheAllS`and`ThreeEyesAreWatc`. See
[N150](../save_aes_identity/RESULTS.md). This is documented save encryption,
with no established Eyes connection. Do not redo that completed trail solely
because the earlier N122entry still names its historical closed acquisition gate.
