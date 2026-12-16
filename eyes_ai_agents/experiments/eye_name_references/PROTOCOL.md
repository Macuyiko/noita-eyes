# N122: exact two-name documentation/registration reference lookup

Read baseline, N115/N121ledger and reports. N121observed both literals in both
images, did NOTestablish their meaning. Separate source lookup, not a retry or
alteration of N121fingerprint. No targetcipher/language/keyfit or newcorpus.

INPUTS unchanged N115/N121noita.exe andnoita_dev.exe hashes. Local primary supplied
tools_modding/lua_api_documentation.txt and.html are known files; read only exact
ThreeEyesAreWatchingYou and SecretsOfTheAllSeeing occurrences with2lines context,
save filehash/line offsets. No broader documentation survey/web required if local
evidence suffices. No game/tool/creator-code/DLL execution or installation changes.

BUDGET: exactly2names x2binaries. Derive name-pointer VAs from N121string offsets
and verify NULterminated literal bytes. Scan .text/.rdata for little-endian32bit
pointers to each name; max16lowest-offset references/name/image. Cache<=512bytes
around each reference, total<=32KiB. Record allcounts/truncations, not absenceof
indirectrefs. Registration candidates: adjacent.rdata(nameptr,codeptr) tablepair
or nearby immediate codepointer .textwithin32bytes ofnameptr, executabletarget.
Atmost2nearest candidate codepointers/name/image, ambiguity remains UNKNOWN.
Disassemble from observedprologue only or candidate entry, atmost2048bytes/firstret
percandidate(max8), staticcandidate not proof of reachability. If a unique plausible
registration wrapper exists, inspect ONE nearest directcall target beyond generic
Lua argument/helper calls pername/image (max4targets,<=8192bytes each/firstret),
only if localdocs/knownN115callee supplies a concrete selection rule. Otherwise
leave callee interpretationUNKNOWN; no adaptivebroadcallgraph. Totalcachedcode96KiB.

QUESTION: do supplieddocs and bounded registration/static code identify these
as rendering/selection interfaces, constants, or another role? Distinguish exact
documentation/literalpointer evidence from inferred wrapper semantics. Strings
alone are not cipherkeys, developer statements or plaintext. A direct local API
signature may identify an interface but not authoringcipher or sourcealgorithm.
Missing/ambiguous/out-of-scope staysUNKNOWN; no compiled-out/globalabsence claim.

RECOVERY/AUDIT: synthetic directreference/relativebranch/adjacenttablefixtures
recover known pointer/function associations; changed pointer bytes rejected.
Independent rawbinary/PE/line-context/inputhash checks for every retained ref/
candidate/documentclaim and source/cachedcode address conversion. No statistical
controls for directprovenance. Capstonepackage5.0.9binding5.0.7recorded. Fullactual
data/corpus.json1036SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
unchanged, sole analysiscorpus. All prior targetdata exposed; any crossreference
is retrospective primarysource evidence, not an unseen plaintext prediction.
Record errors/exactscope/code/inputhashes/ledger; baselineverifyafter. GoalUNSOLVED.
