# N158: four observed post-unpacking helper callees

Frozen before acquiring callee bytes. Model/hypothesis: the known installed
Eyes storage function passes its unpacked data through helper VA0x61ec60;
its four direct callees may distinguish parsing/drawing operations from a
runtime transformation. This does not assume the helper is a renderer or that
the authoring cipher exists in the executable. Question: what literal operations
and referenced strings occur along these four immediate edges? No global absence
claim follows from uninspected calls, indirect targets or bounded spans.

Input noita.exe SHA256
808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd;
local installed provenance, not authenticated original build. Edge source
experiments/eye_asset_peer/report.json. All four direct callees in instruction
order: 0x61e880,0x61eaf0,0x61e5c0,0x8d8a70. No parameter fitting or guessed names.
Budget exactly these four first4096-byte section-clipped spans (<=16384bytes),
recursive within-span CFG using existing N149 decoder; NO callee recursion,
backward prologue search, developer build, alternative fingerprints, table dumps
or execution. Record every further direct/indirect call as uninspected. Outside
edges, undecodable instructions and node caps remain UNKNOWN. First32 distinct
operand-referenced .rdata ASCII strings4..128bytes, first instruction order.
No additional names/targets if the check is inconclusive.

Preflight before actual acquisition: six fixed N149 branch/return/indirect CFG
fixtures. Independent no-Capstone/no-producer checker verifies the fixtures,
source-derived exact target list, source hashes, PE/cache/address/operand bytes,
CFG edge classes/closure and all string selection. Three actual report damages
cache/address/edge must be rejected. This checks bytes and bounded acquisition,
not independent normal-instruction decoding or formal machine semantics. No
cipher recovery calibration or statistical negative is applicable: no ciphertext
score, fitted key or model selection. Synthetic damaged artifacts check the audit,
not semantic identity. Manual interpretations must be separated from observations.

Full1036 data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
unchanged; corpus positions zero-based/header-inclusive/half-open. Machine VAs
and file offsets explicitly labelled, byte intervals half-open. All target data
previously exposed; no holdout or new plaintext prediction. N121/N157 failed
peer gates unchanged. N150 save encryption remains unrelated to Eyes unless new
independent linkage appears. End with concise ledger result and baseline verify;
goal remains unsolved unless mechanism/key/meaning actually established.
