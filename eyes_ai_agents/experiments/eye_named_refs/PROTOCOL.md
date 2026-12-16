# N147: direct references to two previously observed binary names

Frozen before reading reference bytes. N121 found literal names
ThreeEyesAreWatchingYou and SecretsOfTheAllSeeing in both installed images,
without classifying their roles. New question: do direct address references
identify registrations, routine candidates or construction data? Falsifier for
a proposed registration: raw bytes do not bind string pointer and function
pointer in an instruction/table context. No expectation of a cipher generator.

Inputs: N115/N121 installed noita.exe SHA256
808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd and
noita_dev.exe d2f7dbeff72b785bdadd068870343d2821cf4bd2f6c58125fe6a90a1b0900285.
Only unsigned local installed provenance; no historical build authentication.
No game/DLL/foreign source execution, debugger, install mutation or contact.

Budget: exact NUL-terminated names only, all exact occurrences in both images.
For each occurrence enumerate all raw little-endian VA pointer matches across
the image; retain first16 matches by file offset, report totals/truncation.
These are raw candidates, not proven instruction references. For each retained
pointer cache at most512 bytes (256 before/after), clipped to its section.
Decode only from nearest preceding 55 8b ec prologue within that window, otherwise
retain raw UNKNOWN. Capstone x86-32 detail mode; require pointer field exactly
coincide with a decoded immediate/absolute-memory field to call decoded reference.
Even this is a static candidate, not runtime reachability. Record subsequent
instruction contexts and direct branch targets in the bounded listing. No
recursive callgraph, alternate symbol strings, remote executable or dynamic run.
At most8 distinct direct function candidates per image, selected by first
reference offset, from adjacent push-immediate pairs containing the name pointer
and an executable-section pointer (both adjacency orientations). Cache first256
bytes at these candidates, decode until first return or cap. Candidates are
possible registration function values, not semantic identification.
Other immediate .rdata printable ASCII strings in selected windows may be read
at most32 per image / max128 bytes each. Do not interpret generic names as keys.

Recovery: synthetic small PE32 images with two sections test file/VA mapping,
exact NUL strings, pointer occurrences, adjacent push recognition. Both positive
orientations and non-adjacent/data/inexact-pointer negatives. Independent byte
checker must reconstruct section arithmetic, all pointer totals, retained bytes
and literal push operands; three corrupted address/context/source records fail.
No significance controls: static address transport is not cipher discrimination.
Independent checker verifies evidence, not general function semantics.

No target fit, plaintext assumptions, new key, language selection or prediction.
Sole corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
all1036 retained unchanged. Zero-based file offsets/virtual addresses explicitly
named; corpus coordinates remain zero-based/header-inclusive/half-open.
All actual data previously exposed; no held-out cryptanalytic evaluation here.

Exploratory lead triage before this protocol: two web searches (Petri Purho Noita
eye puzzle cipher interview; site.kloonigames.com Noita eyes encryption cipher),
one open https://github.com/ngraham20/NoitaCryptographyResearch. No usable creator
constraint identified. A research-tool README is not a decrypted result. These
were not source selection by ciphertext score; no new web search is part of N147.
