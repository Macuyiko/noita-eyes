# N374 — acquired and checked a real pretrained resource

Resource/format audit PASS, not a language or cipher recovery result.
The public doranchak/azdecrypt mirror is pinned at commit
3f3e1f18195bb471eae548c69a2a7cc1fe4d2223. It is not an authenticated historic
author's build. No downloaded code, compiler, executable or archive was run.

Four files downloaded: README, loader source, English-with-spaces5gram INI
and its6,580,433-byte gzip. Each byte count and Git blob hash matches the
recursive manifest. All442 Git trees were reconstructed; the root
626ce760774ca566e31c21d208ce4aad501156fe matches the commit metadata. This is
consistency against pinned public metadata, not an independent authorship proof.
The manifest response's top-level sha echoes the requested commit, so it was
not used as a root-tree hash.

INI alphabet is exactly ABCDEFGHIJKLMNOPQRSTUVWXYZ followed by a space.
Loader source uses one unsigned byte per dense5gram entry. FreeBASIC's primary
array documentation https://www.freebasic.net/wiki/ProPgArrays specifies
last-index-contiguous storage. The layout was frozen before linguistic lookup.
Decompression gives exactly27^5=14,348,907 bytes, SHA256
04e19874b16b10829113f84b7cf512653af7a8b2b3e0a5738661d93fa7f213a8.
Independent checks cover all bytes/histogram,243 toy index round trips and258
fixed-seed/end-point resource addresses. Unsupported characters are rejected.

scorer.py exposes raw byte lookups and sums only. It does not implement the
full AZdecrypt objective or calibrated log probabilities. INI factor55.91,
entropy weight1 and temperature800 are retained as source settings, not adopted
as our parameters. This resource cannot directly score digits or Finnish letters.
Its alphabet does not establish the Eyes' plaintext alphabet or language.

No corpus scoring, cipher fits or selection were performed. All1036 symbols
remain unchanged and previously exposed, with raw zero-based/header-inclusive/
half-open coordinates. Result and independent checker hashes are in
check_result.json. A new frozen recovery gate is required before evaluating
any Eyes mechanism with this scorer; this is not a replication of the paper's
large8gram solver.
