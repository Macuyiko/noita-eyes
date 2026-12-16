# B03 provenance inspection before N34fitting

The retained `evidence/full_fit.json` and read-only archived
`C:/Users/Seppe/Desktop/eyes/clean_gak/attack/community_repro/submitted_keys/first_26_verified.json`
have exactly the same SHA256:
`b6f3b1c950d62f5523f3394a20126da6fe248b419c5407555946c5edde641932`.
This agrees with `provenance.json`. No archive file was executed or edited.

The directly relevant old verifier was read, not imported:
`C:/Users/Seppe/Desktop/eyes/clean_gak/attack/verify_community_permutations.py`,
SHA256`5189e296974cb63be0dbd6213d8caf9bb7e1c58316750c65ce127ecc948aa307`.
It accepts pasted Python list literals named `first`/`second`, validates83-card
permutations, tries source/inverse orientations, derives the selector whose
head equals the required card's current deck position, and checks full replay.
It exports a source-orientation table with an identity reset if all9panels replay.
This verifies mechanical compatibility, not who supplied/constructed the table
or whether the decoded selectors are natural language.

The retained metadata explicitly says:

```text
source = user-provided community table; authorship unverified
table_name = first
body_operations_used = 26
shared_equality_groups_satisfied = 6
total_shared_equality_groups = 156
clipboard_sha256 = 513ff22bf0bcb5822e3f8cc28463e03f82515e304240f9f426ff4d2daa1cb216
```

The clipboard digest IS present. An early planning note said no original
clipboard receipt was retained; that was imprecise and is corrected BEFORE
any N34fitting. The original pasted bytes, community URL/person, construction
procedure and selection/crib history are not established by this hash. The
operations themselves are of course retained. There is no proof that this
table was constructed without exposure to the entire ciphertext or supplied
plaintext hypotheses. Its all-corpus replay must be treated as fitted.

The6/156figures above are imported legacy metadata, not newly revalidated
plaintext equalities, a language score, or a requirement imposed by N34.
Plaintext alignments remain hypotheses. The old verifier describes its
output labels as "plaintext_symbols"; this is not an authenticated letter map.

No old research log was loaded. Other directly relevant old code inspected
(`audit_completion.py`, `verify_patterns.py`) distinguishes trajectory-preserving
completion and assumed equality policies from ciphertext-forced keys. None is
an N34executable dependency or an inherited proof about this key's authorship.

N34uses only the local byte-preserved key and canonical analysis corpus.
The known full-corpus exposure remains even if a later letter assignment is
frozen on the first two-thirds. No experiment here can retroactively produce
an untouched historical-key holdout.
