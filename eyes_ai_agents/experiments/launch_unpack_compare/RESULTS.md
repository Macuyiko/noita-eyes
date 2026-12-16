# Launch and current unpacker comparison

The manifest-bound launch and installed current release unpackers
have the same 1,049 instruction positions, mnemonics and lengths
from the constructor prologue through its first return. At 153
positions the bytes differ, confined to addresses or displacements.
The raw audit classifies 148 direct calls, one indirect call, three
absolute loads, and one address push in the setup prologue. The six
distinct direct call targets map one-to-one between the builds.
Ordinary immediates and local branch bytes are identical.

Both divide-by-seven callsites lead to helpers whose first 104
bytes through their first return are byte-identical. Therefore
the launch version uses the same observed low-digit discard in
the unpacking loop. The other callees and any behavior after their
calls are outside this comparison. This is bounded static evidence.

The raw auditor initially treated every call as direct and stopped
at the indirect call. The corrected audit distinguishes both
encodings and verifies the raw differing bytes against the saved
current listing. The mutation check changes one ordinary immediate
and verifies that normalization retains the difference. Neither
binary was executed. All 1,036 cells were retained and previously
exposed. Build provenance follows N524's local cached manifests.
