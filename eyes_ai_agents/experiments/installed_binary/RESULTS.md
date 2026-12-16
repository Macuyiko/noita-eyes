# N115: installed executable contains the complete published Eyes storage data

All150[low32,high32]words were extracted from literal operands in the installed
noita.exe, without filling any word from the expected table. A separate raw-byte
collector reproduces all9case arrays, independently decodes3194storage tokens
(3108glyphs+86rowends), and matches all1036symbols and all9lengths in the unchanged
analysis corpus. Overflow-limited re-encoding independently reconstructs every
word and its boundary. This links the local executable bytes to the transcription.
It does not recover plaintext or a cipher mechanism.

Executable SHA256:
808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd.
File size15460864. This is an installed local file, not an authenticated original
depot/build. Local Steam metadata was recorded in N114; no content-manifest
verification was performed. PEsections include .detourd and .detourc; their origin
has not been established. Do not infer a pristine or modified historical build
solely from those names. The dev executable did not yield the complete table under
the fixed signature scan; this does not exclude other representations there.

Static range: file[2220384:2224762),4378bytes from located prologue to first return;
1049instructions. Located windows total7549unique bytes (budget<=36864). .text
RVA4096/raw offset1024, image base4194304, so VA=fileoffset+4197376. Case selectors
0..8 lead to literal two-field stores and a shared append-call tail. All300logical
word-field observations are checked; shared tails mean297distinct physical MOV
instructions. Message sizes are14,15,17,15,20,18,17,17,17words and canonical full
lengths99,103,118,102,137,124,119,120,114. IDs match named panels by exact content;
world placement/callers were not inspected.

The post-table listing pushes7to a helper and forms7*q as8*q-q before subtraction,
then reverses a constructed byte sequence. This is compatible with the known
base7unpacking. Helper targets were not independently disassembled; these
observations are not a complete proof of helper/runtime/rendering semantics.
No numeric83alphabet, triangle grouping, initial deck, PRNGseed, plaintext or
language is established by this storage routine. The authoring cipher pipeline
was not identified. No game instructions or creator code were executed.

Capability:64generated9case MOV/shared-tail fixtures,6185pairs recovered and128
truncation negatives rejected before actual operand extraction. Actual audit
imports neither Capstone nor the extractor. It reads case selectors, relative
branches, C7literal stores, LEA/PUSH/CALL/JMP boundaries directly from bytes,
reconstructs arrays, independently decodes/re-encodes and compares the full corpus.
Three damaged actual inputs are rejected: changed immediate, changed selector,
swapped message arrays. This is a finite byte grammar for this observed routine,
not a general disassembler or global control-flow/call-graph proof.

Tool package metadata says Capstone5.0.9; its binding reports5.0.7 and core reports
(5,0,1280). Both are recorded, not silently equated. No web queries or source opens
were needed in N115; local package metadata, synthetic checks and independent
raw-byte audit supplied tool verification. Expected N11words located windows;
all data were already exposed, so this is retrospective source confirmation.

Reproduce independent check:
`uv run --no-project python -X utf8 -B experiments/installed_binary/check.py`.
scan.json binds both binaries/PEheaders/signature locations; disassembly.json binds
the bounded cached window/tool/listing; extraction.json binds exact operands,
all data and producer hashes; audit.json binds independent coverage/code/negatives.
No original-build authentication, creator attribution, decryption or general
cipher exclusion is claimed. Full solving goal remains active.
