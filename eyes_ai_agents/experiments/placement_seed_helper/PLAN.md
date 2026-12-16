# One direct placement-initialization helper, no recursive callgraph

N229 leaves call0x61ff45->0x44d070 uninspected. Before the call, ECX points to
local[ebp-0x28], and XMM1 receives the unsigned-double form of global[0x1205004]
XOR0x0e4bc7e0. Afterward the caller reads the local and runs Park-Miller-style
placement arithmetic. The global's identity and full initialization remain
unknown. Do not call the salt a puzzle key/world seed without source evidence.

Read-only native source inspection, not a cipher fit/statistical search. One
entry0x44d070, at most256instructions within4096bytes from that entry; direct
CFG only, calls recorded but not followed. Returns terminate; indirect jumps,
outside edges/decode failures/caps remain UNKNOWN. At most16direct absolute
scalar operands may be read (size<=8); no keyword/string or whole-callgraph
search. No game/foreign-code execution, settings/save changes or creator claims.

Verify the exact original callerE8bytes/target first. Synthetic movsd-store/ret
and direct-branch fixtures check decoder/control flow before target. Bind
current native executable/N229report/corpus/code/plan hashes; all1036corpus
loaded/countchecked but UNUSED. Independent byte/address/call/scalar/edge audit;
same Capstone decoder is not independent instruction semantics. Manual function
interpretation is scoped to inspected code and does not prove general absence
of other keys, hidden paths, or deliberate world-position meanings. VAs/file
offsets explicitly named, separate from raw corpus coordinates. Stop here.
