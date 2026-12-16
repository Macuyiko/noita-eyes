# N121: fixed renderer fingerprint has no development-build match

The99byte release fingerprint (91concretebytes/twomasked absolute-address fields)
matches exactly once in noita.exe at file2220128, VA0x61ec60. It has no match in
the installed noita_dev.exe under the one frozen fingerprint. This is UNKNOWN,
not proof that the renderer, Eyes, cipher generator or authoring code is absent.
Compiler/build differences can change a byte pattern without changing semantics.
No alternative fingerprint, length or normalization was tried after this outcome.

Because no unique development peer was located, the preregistered direct-reference
trace gate did not open. No caller windows, peer windows, referenced strings or
new callgraph were inspected. Only the256sourcebytes were cached. The independently
known N115post-unpacking call at file0x21f22e still points to VA0x61ec60; this is
verified by relative-displacement arithmetic, not a named function assertion.

Both installed binaries retain their N115hashes:
noita.exe808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd;
noita_dev.exed2f7dbeff72b785bdadd068870343d2821cf4bd2f6c58125fe6a90a1b0900285.
Local unsigned metadata remain unverified against pristine/historical Steamdepot
contents. No game/DLL/creator-code execution or installation modification occurred.

The separately frozen .rdataASCIIkeyword probe retained10strings from eachbinary,
without truncation. Among them are exact literals ThreeEyesAreWatchingYou and
SecretsOfTheAllSeeing in BOTHimages. Their roles are not established here: they
could be identifiers, messages or other constants. Neither is adopted as a key,
plaintext, developer statement or cipher specification. They are inspectable
source leads for a separately bounded reference/registration lookup. Generic
eye/secret strings were also recorded; no cipher/encrypt literal was found in
this specific ASCII probe. Other encodings/locations are outside scope.

Before fingerprinting, synthetic relocation fixtures matched when address fields
changed, rejected an unmasked-opcode change, and independently checked two relative
branch destinations. The audit imports no Capstone or producer matcher: it uses
a concrete-byte anchor and raw masked comparison to rescan both .text sections,
manual ASCII runs to reconstruct the selected strings, independent PE arithmetic,
and source/cache/report/code hashes. Damaged opcode, masked-address value and source
bytes are rejected through the same fingerprint verifier. No peer identity or
runtime reachability is proved by a byte match.

Original check.py exited1in its negative fixture because it assumed a relative
field existed in the actual fingerprint. No PASS was emitted. The original failed
checker remains unchanged; resolve_check.py makes exactly three recorded fixture/
selfhash substitutions into check_resolved.py. That resolved checker passes.
checker_resolution.json/CHECKER_RESOLUTION.md preserve exact old/new code hashes
and the StopIteration context. Source inputs, protocol, fingerprint and report
were not changed. Synthetic relative tests and the actual known N115call remain
separately verified.

Evidence: report.json/preflight.json bind source/code/tool hashes and all20string
records; audit.json binds resolved code and exact coverage. Independent command:
`uv run --no-project python -X utf8 -B experiments/dev_renderer_trace/check_resolved.py`.
This comparison provides no plaintext, key, mechanism, authorship authentication,
new analysis corpus or solution. The full1036symbol corpus is unchanged and the
solving goal remains active.
