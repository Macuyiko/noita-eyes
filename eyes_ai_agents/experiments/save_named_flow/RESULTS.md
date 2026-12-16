# N148: save-path serialization and conditional buffer transform

Two root functions were acquired at N147-observed release VAs0xd1c6a0 and
0xd1c8a0. Their bounded listings reach returns after334 and339 bytes, with all
direct branch destinations present. Four executable direct-call targets are
common to both roots, in frozen root0 callsite order:0xdbcc00,0x937060,0xddeef0,
0xdfccca. All four were inspected; none was omitted by the eight-target cap.
Six4096byte caches total24576bytes. No additional .rdata ASCII string was found
under the operand lookup. No development-image expansion or runtime execution.

Observations: the roots create an output-like object through an indirect call
and0xdbcc00, place its stack-local address at[ebp-0x18], place the address of
incoming[ebp+0x10]at[ebp-0x14], then invoke0x937060. That callee recursively
traverses pointers in a vector-like[esi+0x38:esi+0x3c]range, calling other
uninspected methods before/after children. This is consistent with tree
serialization, not proof of XML semantics. Both roots then invoke0xddeef0 twice.

At0xddeef0, if[esi+0x10]is nonzero and[esi+0x1c]is nonzero, the latter pointer
is passed to0x576780 with48stackbytes reserved. The buffer pointer (inline or
heap according to[esi+0x14]>=16)and its[esi+0x10]length are then passed in
ECX/EDX to direct callee0x809be0. Afterwards the same buffer/length can be
sent to an indirect method at vtable+0x10 through[esi+0x18], and the length
is set to zero. No full interprocedural or indirect-call semantics are proved.

Model-conditional interpretation:0xddeef0 is consistent with a buffered flush
that optionally transforms data using a copied48byte configuration before
writing it. N147's caller similarly copies48bytes from the area containing the
two adjacent name-derived string objects before invoking the roots. This makes
save-data configuration/key material a concrete hypothesis. The actual role of
the two strings, copy semantics, transformation algorithm and Eyes connection
are still UNKNOWN;0x809be0 was outside this experiment's acquired set.

An implementation defect was found in the reused listing helper: its firstRET
test missed Capstone's 'repz ret'. Original report.json/listing.txt are preserved.
For shared helper0xdfccca, report_corrected.json clips10instructions to3 and
34decodedbytes to10; its conditional branch leaves that corrected extent.
The original COMPLETE status must not be read as protocol-complete first-return
handling. All caches, roots, gates and target selections are unchanged. This
helper compares ECX against the same global used in root prologues/epilogues;
security-cookie checking is a plausible role, not an inspected failure path.
RUN_STATE records the correction and a corrected-count assertion failure.

Independent checker imports neither producer nor Capstone; it reconstructs PE
arithmetic, all six caches,393corrected instruction byte records,170operand
field/relative-displacement calculations, all direct calls/branches, both root
shared-target gates and corrected first-return bounds. Three damaged target,
cache-hash and byte-count artifacts are rejected. It verifies static evidence,
not independent instruction decoding, full dataflow, cipher semantics or runtime.
The synthetic rel32/firstRET/shared-selection preflight passed. No statistical
controls, language fit, key search, plaintext or general exclusion is claimed.

Exact protocol/code/input hashes are in report.json/report_corrected.json/audit.json.
Installed release hash remains808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd,
unsigned local provenance. Sole analysis corpus data/corpus.json remains full1036
SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All machine locations explicitly VA/fileoffset; corpus coordinates remain
zero-based/header-inclusive/half-open. Actual data exposed, no unseen prediction.

Next: inspect precisely0x809be0 and its required direct dependencies under a
separate protocol. Avoid interpreting save encryption as the Eyes mechanism
without an independent connection and a calibrated predictive test.
