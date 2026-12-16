# N374 parser / integrity check, frozen before full decompression

The first64 decompressed bytes contain values outside the INI alphabet. The
reader therefore takes its binary branch: one unsigned byte per dense entry.
Source AZdecrypt.bas lines37863-37865 allocate g5(0..26,0..26,0..26,0..26,0..26);
lines37952ff load bytes through a pointer in memory order. The primary FreeBASIC
manual https://www.freebasic.net/wiki/ProPgArrays and KeyPgDim specify last-index
contiguous row-major order. Freeze index ((((a*27+b)*27+c)*27+d)*27+e).
This order is established before any linguistic lookup, not selected for score.

Budget: decompress once with expected-size+1 cap (27^5=14,348,907 bytes), reject
any mismatch; record SHA256 and all256 byte counts. Save dense model.bin only
if exactly sized. Audit all downloaded byte counts/SHA256/Git blob hashes and
reconstruct every Git tree in the recursive manifest, binding its root to the
commit's tree. Do not confuse the tree-API response's sha echo with root tree.

Recovery checks: exhaustively test mixed-radix encode/decode on all243 tuples
of a3-symbol5gram toy with position-distinct values; independently decode256
fixed-seed resource addresses plus endpoints using division and positional
powers, comparing their bytes. These test indexing, not learned language or
cipher recovery. No corpus scoring, no fits, no selection or target split.
Retain resource's27-character alphabet exactly, including final space; reject
unknown characters. Expose only raw byte lookup/sum, not normalized likelihood
or a claimed complete AZdecrypt score. No foreign code execution. Full-corpus
hash/count1036 unchanged. A later language recovery gate requires its own plan.
