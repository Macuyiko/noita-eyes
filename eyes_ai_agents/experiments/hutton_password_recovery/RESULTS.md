# Password recovery stalls on the shared opening; no actual search

The seven-ordinal Hutton-v2 password recovery gate fails. One fresh h0 plant
recovers its unique password and all plaintext, but the next h1 plant with
the actual shared-opening branch pattern exhausts 500,000,000 password trials
in 16.961 seconds without an incumbent. This is UNKNOWN, not an exclusion.
Two later plants and every actual/control fit remain UNRUN. No Eyes text,
key, language or cipher mechanism was recovered or excluded.

This differs from N285/N328's literal password readings: the password entries
are all unknown, each ranges 1..83, and decoding is constrained by a fixed
37-symbol literal plaintext support (digits, uppercase letters, underscore).
No dictionary word, initial keyword, letter fitting, plaintext alignment,
language scoring or language-dependent ranking was supplied. The support,
numeric initial order, seven-entry period and reset/frame are hypotheses.
Hutton's documented rule is adapted to83; no creator connection is established.

The first plant's complete search tries1826 ordinals and finds only
[61,62,34,8,30,3,34]. The independent domain-intersection enumerator obtains
the same key and exact search counts; literal position-map replay reconstructs
all1036 cells including348 reserve characters. This is recovery of a generated
key, not a historic key. The second plant has a true supplied password
[83,62,32,26,22,59,42]; its h1 search visits only part of the first-ordinal45
branch before the cap, so it never reaches that true first ordinal83. Its
54,728,879 complete seven-entry prefix candidates all fail later prefix
support checks. No UNKNOWN branch was counted as rejected. The h1 generated
truth directly encrypts/decrypts all1027 modeled cells, but is not recovered.

The four source/key cases and sequential stop policy were fixed in PLAN.md.
The two generated datasets use fresh random passwords and pinned English prose,
with the first seven inputs assigned along each actual-frame prefix trie.
Shared raw prefixes remain shared, and sibling branches remain distinct.
This preserves that difficult opening structure, not the entire corpus's
isomorphs or all later dependencies. All target data and source resources had
previous exposure. Prefixes are raw[h:floor(2*n/3)]; h0 688, h1 679;
348 reserve cells do not select keys. Raw coordinates zero-based,
header-inclusive, half-open. All1036 sole corpus cells loaded unchanged.

Before recovery,32 n5/period2 cases match full25-key enumeration, and independent
candidate-domain intersection has the same surviving keys and counts. Trial-cap
and empty-support negative checks pass. No calibration seeds/text were replaced.

Independent check.py rebuilds prose normalization, keys, trie inputs, every
source emission using a card-to-position dictionary, key/input/plan/source
hashes, prefix freezes, every retained output and reserve count. Completed
plant0 is fully re-enumerated with a different approach: derive permitted
ordinals from supported plaintext positions, intersect across all panels, then
recurse using linear deck scans. This avoids the producer's inverse-position
lookup/try-every-ordinal approach. Plant1's UNKNOWN is NOT independently
enumerated or certified infeasible. Source truth is replayed, not promoted to
recovered evidence.

Audit corrections: before auditing, explicit trial/time/solution guards were
added to the independent enumerator (initial version retained in
check.pre_budget.py). First full-size audit then caught that its default
underscore index was wrongly hardcoded76; the producer correctly computed78.
That audit failure and source are preserved in check.support_initial.py.
The checker now derives the index from the literal alphabet, asserts the
reported support, and rechecks all32 tiny cases plus the full profile.
No producer, frozen key, search result, model, budget or calibration outcome
changed. The final independent receipt is PASS.

Reproduce with numpy2.3.5 and numba0.62.1:

    uv run --no-project --with numpy==2.3.5 --with numba==0.62.1 python -X utf8 -B experiments/hutton_password_recovery/check.py

Exact hashes are in result.json, preflight.json and check.json. The experiment
does not justify further password length/keyword/support variants or increasing
the failed run's limit. A different method would need to use later constraints
without enumerating the huge early shared-prefix survivor pool. Puzzle unsolved.
