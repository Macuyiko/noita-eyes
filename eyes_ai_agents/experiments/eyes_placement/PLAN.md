# Direct callers of the Eyes storage renderer

Question: does the direct calling context of the already identified storage
routine reveal panel placement, panel selection, or a separate data-dependent
transformation? These are hypotheses. No cipher model/key/crib is being fitted.

Source: read-only installed noita.exe, SHA256
808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd.
The N115 instruction listing identifies entry VA 0x61ed60. N115 did not inspect
callers/world placement. N158 inspected downstream glyph helpers instead.
Local installation is not authenticated historical source/build.

Freeze one-hop budget before acquisition: inventory all raw E8/E9 rel32 byte
candidates targeting exactly 0x61ed60 in executable PE sections, and every
literal little-endian 32-bit pointer to that entry anywhere in the file.
Raw candidates are not automatically instruction-boundary/code references.
At most the first 16 branch candidates in file order get a context: nearest
55 8b ec prologue within 2048 bytes before the candidate, through 2048 bytes
after it, bounded by section. At most 16 pointer candidates get +/-128 bytes.
No recursive callers/callees, entry alternatives, developer binary, or runtime
execution in this pass. Explicitly report missing prologue, truncation, unknown
control flow, and references not reached from the candidate entry.

Use the existing small current-workspace PE/CFG utility. Recover an implanted
rel32 reference at a synthetic known file/VA offset, reject altered displacement;
replay six existing branch/return fixtures. Independent raw PE/address/byte
checking must verify the actual candidate inventory and cache contexts.
These are mechanical checks, not a statistical null or authoring evidence.

Falsifier for a concrete claimed placement/transform: actual byte/dataflow must
disagree. An unresolved caller means UNKNOWN, not absence of other paths.
Only directly inspected operations may support semantics. No language fits or
corpus searches; sole analysis corpus remains all1036 data/corpus.json values,
SHA256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All target data already exposed; no blind predictions. Record exact source,
utility, plan, code, cache hashes; machine VAs/file offsets explicitly named.

Post-listing data-read addendum (before reading the values): the single reached
caller 0x61fe80 references scalars at VAs 0x1053510 and 0x1053be0 (8 bytes each),
0x1053f20,0x1053e24,0x1053dfc (4 bytes each), and an ASCII comparison string at
0x1008f84 (max128 bytes through first NUL). Read only these direct operands to
interpret coordinate arithmetic. No new executable function or recursive edge.
Keep the initial plan hash in report.json; this explicitly later addendum is
bound separately in data.json. Interpretation remains post-acquisition.
