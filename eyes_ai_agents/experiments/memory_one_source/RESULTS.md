# Finnish Grimm passages fail a stationary previous-cipher feedback source gate

**No key, text, language or mechanism is recovered.** Neither retained version
of the candidate Finnish Grimm collection supplies a compatible E1/W1/E2
passage triple under the model below. This is not a general exclusion of
feedback ciphers, the Finnish language, Snow White or the collection under
other mechanisms.

| Source profile | Required23-character three-way forks | Full local E1/W1/E2 candidates across those forks | Joint P triple |
|---|---:|---|---|
| Finnish letters | 18 | 0 / 0 / 0 | none |
| Same letters and collapsed spaces | 44 | 2 / 1 / 1 | none |

The four spaces-profile candidates belong to four different source-prefix
forks, so no fork has a full three-panel domain. There are zero complete
candidate triples even before cross-panel table constraints. Producer DFS
visits two partial nodes, far below the frozen one-million-node cap. There
is no timeout/UNKNOWN or unsearched join promoted to an exclusion.

## Exact model and deductions

Assume a shared stationary table `c[t]=F(c[t-1],p[t])`, deterministic and
injective in the input character for each fixed previous cipher symbol.
There is no hidden clock, longer state, separate plaintext feedback or
homophonic choice. No26-letter or other arbitrary input-size cap is imposed.
This includes deterministic fixed-slot previous-output omission and mixed
additive ciphertext-autokey encoders as narrower cases. It does **not** include
omission encoders with multiple randomly/changing chosen slots for one letter.

For a fixed previous cipher symbol, the equality pattern of the next outputs
must exactly equal the equality pattern of their input characters. This gives
key-independent necessary constraints, without selecting an alphabet order,
numeric wheel, language score or supplied plaintext crib.

E1/W1/E2 share `c[1:25]`, but their c[0] values differ. Consequently their
inputs at raw[2:25] must share23characters and then branch three ways at raw25.
Their raw1 inputs need not agree, because the predecessors differ. All
source23-prefix forks are enumerated at body_source_start+1. Each candidate
must fit the panel's entire raw[1:n] payload:98/102/117characters. Every source
start, overlap and full-length candidate within the unchanged collection is
allowed; no tale or source passage was selected in advance.

Scope clarification after evaluation: the implementation has always used the
observed raw0 value as the feedback predecessor for raw1. It may be an IV/initial
feedback value or an ordinary first cipher output whose input is not modeled.
This does not cover an unrelated metadata cell that the encoder ignores before
using a separate unknown state for raw1. The initial protocol's phrase that
raw0 could be metadata must be read in that narrower feedback-value sense;
no implementation, source parameters or recorded result changed. If raw0 is
ordinary text, any complete source passage would have a suffix supplying the
tested raw[1:n] passage, so the test is still a necessary relaxation.

The test uses the P group only as a necessary subproblem. All nine complete
rows/all1036cells are loaded and hash-checked; no corpus fixture is truncated
or substituted. All320P cells participate in transitions/payload positions;
the other six rows are not constraints in this gate. Source positions are
normalized-text offsets, separately named from raw zero-based, header-inclusive,
half-open cipher coordinates. The first-cell semantics remain unknown.

## Candidate source, not established Finnish plaintext

Exactly the N146/N250 Gutenberg45046 transcription and its fi_letters/fi_space
normalizations are reused:399367/465383characters. The whole retained
Gutenberg body, including front matter and other tales, is considered. There
is no edition change, normalization repair, source expansion, mixed profile
or selected tale. The historical lumikki hash discussion is only motivation
for this candidate source; it does not establish a source/key/language.

All target/source had previous exposure. This is whole-passage consistency,
not a blind evaluation, withheld suffix forecast or predictive plaintext.
N250's prefix-only spaces compatibility and N252's ordinary-deck result keep
their separate scopes. Neither was inherited as a result for this mechanism.

## Recovery and independent audit

Before target matching, all768tiny loopless3-state/binary-input cases agree
with exhaustive stationary encoder keys. Two fresh full-shaped plants use
37- and63-character input alphabets, shared83-row keys and known P source
passages. Their true triples are retained and a compatible triple is found
under the same scanner/node budget. This tests compatibility recovery, not
blind identification of a complete key or a unique plaintext. All1036plant
cells are physically replayed by the independent checker. Lost-branch and
duplicate-only negative sources reject.

The producer filters candidate offsets with equality/inequality position lists
and joins by incrementally merging an F table and its inverse. The checker
independently builds per-predecessor repetition-pattern partitions for local
domains, then three cross-panel pair-compatibility graphs; a graph triangle
is equivalent to joint consistency because all restrictions are pairwise.
It regenerates every23-prefix fork with a different source indexing method,
every local domain and all joint existence results, both normalizations from
the raw Gutenberg bytes, planted keys and all fixtures. Fresh audit PASS.

A global raw renaming preserves all predecessor/output equality partitions,
including cross-panel ones. This is an invariance check, not a statistical
null, significance result or independent evidence for the mechanism. No
language scoring or arbitrary F-table key search is used on actual data.

Corpus SHA256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Raw source SHA256 `b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2`.
Result SHA256 `d276f795658786d0023131e81aff6d879df0eb56b586a858ca04ecc57a194a26`.
All normalized-source/code/protocol and exact planted input/key hashes are
bound in result.json; audit.json additionally binds the independent checker.
No actual key/table witness exists.

```text
uv.exe run --no-project python -X utf8 -B experiments/memory_one_source/check.py
```

Stop at this source/model gate. Do not force Finnish, change the first-cell
state policy after the result or grow this into another blind solver loop.
