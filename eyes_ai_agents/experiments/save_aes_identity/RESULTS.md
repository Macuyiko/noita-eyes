# N150: save-path AES-128 CTR identity established by static comparison

The observed save-buffer code implements AES-128 in counter mode. All256Sbox
entries match a mathematical GF256 inverse/affine construction, and all ten
used round constants match powers of2 under the AES polynomial. The unused
Rcon[0]is0x8d. The71instruction round helper operates on four columns with
out[i]=a[i] XOR t XOR xtime(a[i] XOR a[(i+1)mod4]), where t XORs all four
inputs. Its coefficient matrix is the AES MixColumns matrix. The previously
observed key schedule, byte permutation and ten rounds complete the static
AES128identification; the counter increment and output/buffer XOR identify CTR.
The detailed instruction-to-operation derivation and primary specification
links are in SEMANTICS.md. This is static identity evidence, not an executed
save roundtrip, formal machine-code equivalence proof or FIPS certification.

The field order traced from the two names gives these exact save-path inputs:

| Role | First16bytes | SHA256 |
|---|---|---|
| AES128key | `SecretsOfTheAllS` | 171b58fd66a69e502dff1d27890d5231a20d88c05ea31d8775ca0e604bf02b0b |
| Initial counter | `ThreeEyesAreWatc` | df34d6f9182a9321389204768db0a1167e65dcbd8c297042f575bbefd72db221 |

After the independent local audit, the user supplied save-format documentation
that names the same algorithm and exact key/IV for `_stats.salakieli`, and
describes `_streaks.salakieli` as AES128-CTR streak data. See USER_CONTEXT.md.
That corroborating text is user-provided and has no supplied origin URL; its
authentication/source independence is not established. It was not an input
selected before the local comparison. No extra binary/key lookup followed it.

This closes the eye-themed-string lead as save-code evidence. There is no
established connection from these save keys or routines to the Eyes cipher.
No Eyes decryption was attempted here; no actual ciphertext evidence was fitted
to this algorithm, no save-file contents accessed and no plaintext/language/key
for the Eyes is claimed. Trying byte encodings or key variants solely because
these strings mention eyes would lack an independently supported connection.

Budget:267new table-analysis bytes at the two exact previously observed addresses;
512helper bytes from an already acquired N149cache, with no new callee discovery.
The complete installed executable was read to verify its unchanged input hash,
not searched for additional clues. Two primary NIST URLs opened, then eight
cached find operations on those sources. The two initial rendered responses and
last four find responses are cached in chunk files; the first four find responses
remain in the chat/tool transcript only. This is partial response-cache coverage,
not complete replayable HTTP/PDF acquisition. The source URLs and mathematical
definitions were available and read; no alternative source or search was used.

Independent noCapstone/noProducer checker reconstructs polynomial multiplication
and inverses independently, checks all267bytes, source/cache/name-prefix hashes,
all71helper instruction bytes/CFG edges through N149's independent checker,
12literal semantic context bindings,1024single-component column comparisons,
32basis cases and three damaged table/helper/constant artifacts. The algebraic
linearity argument extends the column identity; finite fixtures alone do not.
The full interprocedural semantic derivation remains a manual static review,
not automatic runtime proof. All producer/checker executions exited0.

Exact hashes are in report/audit; installed unsigned release hash remains
808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd,
not authenticated against a pristine historical build. Sole analysis corpus
data/corpus.json/full1036 is unchanged SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Corpuszero-based/header-inclusive/half-open; machine locations are explicit VAs
and file offsets. No statistical controls/pvalue or unseen target prediction.

Next work should return to mechanisms or construction evidence connected to the
Eyes. This result supplies neither a reason to treat save encryption as that
mechanism nor a blanket exclusion of AES under other representations/keys.
