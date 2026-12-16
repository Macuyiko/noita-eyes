# N125: recovered community Wadsworth demonstration

The two source URLs that N103 could not read are now recovered through default-
trust HTTPS as inert bytes. Six requests total: two failed web opens, followed
by four HTTP200 downloads (tree, herm.lua, wadsworth.lua, hermetic.lua),18944bytes.
No sandbox DNS failure, escalation, Lua import/execution or target fit occurred.
The old web failures remain preserved; this is new source access, not a rewritten
historical outcome.

herm.lua is a demonstration: it resets a Wadsworth state before each of nine
numbered English Hermetic sample passages and runs ring1 to ring2. The active
input ring concatenates38- and76-byte ASCII literals, giving114positions and
37distinct characters. The output ring is referenced as abc.ascii32;
alphabets.lua was not fetched, so its precise contents/length are unresolved here.
The sample passages are supplied demonstration inputs, not recovered Eyes text.

The library uses one accumulated offset. It searches strictly after the current
input-ring position for the next requested character, wrapping if needed;
the shared forward shift is positive and at most one input-ring revolution.
Each output read uses the accumulated offset modulo that ring's length.
The run loop appends one byte per input byte. This is a source-semantics reading,
not a runtime test or evidence of historical Noita construction.

The114-position ring is outside N22's exact <=41-position input-wheel exclusion.
N22 remains valid in its original scope; no general Wadsworth exclusion or new
Noita compatibility claim follows. A larger/repeated-character wheel would need
its own frozen complete model and unknown-key recovery test before actual fits.

record.py verifies raw acquisition hashes, tree file-size records, compatible
Git blob ETags, seven literal line/context bindings and three damaged-context
rejections. This checks source integrity/context, not independently verified
semantics, full git-tree history, or account/creator identity. Ref-bearing HTTPS
URLs alone are not authenticated commits. report.json records all hashes and
scope. All actual1036corpus cells remain unchanged; no plaintext, key, language
or solution is established.

Original files at the retained ref:
- https://git.ignore.pl/noita-eyes/plain/herm.lua?id=f5b9bbd680499302321e83633f4051ac0e85252d
- https://git.ignore.pl/noita-eyes/plain/wadsworth.lua?id=f5b9bbd680499302321e83633f4051ac0e85252d
- https://git.ignore.pl/noita-eyes/plain/hermetic.lua?id=f5b9bbd680499302321e83633f4051ac0e85252d
