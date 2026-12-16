# Formulaic prose matches the opening tree without identifying plaintext

One speculative source pass tested Project Gutenberg English King James Bible
#10. There is no inspected creator statement linking this source to the Eyes.
The control is the already retained Adventures of Sherlock Holmes (#1661).
Both were normalized once to lowercase English letters and space, retaining all
content between Gutenberg markers, including headings and verse-number gaps.

The exact necessary fingerprint is the nine body lengths and their entire
pairwise longest-common-prefix tree: root2, P24, Q5, Q4-9, Q3-20. It follows
ONLY under common-reset, deterministic, causal, one-character/one-output,
locally injective encoding with the first raw symbol external. These properties
are not established for the Eyes. No alphabet cap or plaintext crib was used.

Both sources have full nine-passage witnesses. Bible has 5,266 P24 candidates,
11,934 Q20 candidates and 5,056 extended Q candidates; Holmes has 39,180,41
respectively. These are prefix inventories, NOT independent ciphertext matches,
full cipher fits or recovered meanings. First selected P branches are:

- Bible: ` a male without blemish ` followed by `and`, `he`, or `of`.
- Holmes: ` have no doubt that she ` followed by `has`, `is`, or `loved`.

The selected Q passages are unrelated in subject to their P passages. Leading
spaces are retained as permitted by arbitrary within-source starts; they were
not trimmed or changed after finding matches. The examples are compatibility
witnesses under a necessary prefix constraint, not candidate decryptions.
All selected source coordinates and complete passages are in result.json.

The Bible search completed in 43.3 seconds; Holmes in 0.7 seconds, both within
the frozen 180-second limit. Both used the identical all-starts helper and
stopped at the first full witness after building the prescribed inventories.
Source lengths differ: 4,018,085 and 537,324 normalized characters. No p-value,
source likelihood ranking or equal-size selection comparison is claimed.

Synthetic exact-tree recovery passed; root-damaged and uniform sources failed.
Independent normalization by character scanning matches the producer regex.
An independent prefix-dictionary/Hall-subset check verifies all candidate sets,
complete Q-prefix sets, source-witness lengths and all 36 pairwise LCPs, against
the actual full corpus. Checks cover producer/plan/helper/input hashes. No
plaintext generator, key, decryption or reserved-symbol prediction is recovered.

Decision: do not expand a Bible hypothesis or scan more books from this signal.
Even the exact nine-opening fingerprint admits unrelated ordinary prose; it is
a weak source discriminator by itself. A future source claim needs additional
cipher constraints or independent construction evidence. Neither source is
excluded, and neither is promoted to likely plaintext.

All 1036 corpus cells loaded unchanged; bodies total 1027. All target data was
previously exposed. Raw coordinates zero-based, header-inclusive, half-open;
source witness coordinates are zero-based normalized-text offsets. No holdout
or historical prediction claim. See PLAN.md, inputs.json, result.json and
check.json for exact scopes and hashes. The only source retrieval was the
frozen official Gutenberg URL, with final URL/status saved in result.json.
Reproduce with run.py then check.py via uv, Python UTF-8, -B.
