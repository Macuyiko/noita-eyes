# N150: bounded AES/CTR implementation identity evidence

Frozen before table/helper inspection or reference lookup. N149's first16byte
inputs,44word expansion,rounds and counter/XOR path suggest AES128/CTR, but actual
Sbox/round-helper semantics were unknown. This is classification of the observed
save code, not new Eyes cryptanalysis or a claim the save strings are Eyes keys.

Inputs: same installed release noita.exe SHA256
808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd,
and hash-bound N147/N149 reports/caches. New binary reads ONLY256bytes at
observedVA0xf08960 and11bytes at0xf08954. HelperVA0x42b210 already lies within
N149cache0x42b100: acquire512bytes there FROM CACHE, no new function discovery.
Use unchanged N149boundedCFG decoder, root athelper/span512; no recursion.
No game/DLL/foreigncode execution, binary emulation, install writes or debugger.

Reference budget: two direct primary opens only, no search or alternate sources:
https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.197-upd1.pdf
https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-38a.pdf
Cache rendered tool responses/source URLs; no assumed raw HTTP authenticity.
If inaccessible, identity reasoning remains explicitly source-limited, no guessed
quotes. Compare observed operations with AES Sbox/key-expansion/MixColumns and
CTR counter/block-XOR specification. Do not adopt algorithm on constants alone.

Falsifier: mismatch of any Sbox entry, used round-constant entry, key-expansion
or byte-round/counter operation. Missing essential helper coverage=>UNKNOWN,
not full identity. Compute all256Sbox entries from GF256 inverse+affine transform
and10usedRcon values from multiplicationby2; index0unused is recorded separately.
Check source-derived column expression against standard matrix multiplication
on all4*256single-component columns and32basis-linearity fixtures. Own abstract
mathematical models only, not emulation/execution of binary instructions.
If helper supports the expression, explicitly bind supporting instruction spans.
No plaintext fit, key search, modified constants or alternate ciphers after result.

Independent checker: own polynomial inverse/matrix arithmetic, all267tablebytes,
cached-helper byte/CFG fields through independent N149checker, source-name first16
prefixes/hash lineages and3damaged table/helper/constant artifacts. This supports
static identity evidence, not full compiler/runtime proof or authoring linkage.
No significance controls/pvalue; specification comparisons not independent target
replications. No unseen cipherprediction/evaluation; all1036corpus remains sole
data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Corpuszero-based/headerinclusive/halfopen; machineVA/fileoffsetexplicit/spanshalfopen.
Installedbuild unsigned/not pristinehistoricalauth. Record allcode/source/keyhashes.
