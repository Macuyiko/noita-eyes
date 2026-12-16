# Full-message extension of one conditional opening candidate

This NEWconditional scope was selected AFTER the N904target prefix screen:
83cards,D49,RIGHTS72,body read window[0,38),public first headANY0..82,
one common initial deck. A3raw[1:13)headword
[19,7,8,18,30,8,18,30,19,7,4,30], interpreted as `this is the `;
B6raw[1:5)[19,7,4,30], interpreted as `the `. These are HYPOTHESES,
not recovered plaintext or ciphertext observations. No other PTties applied.

K38 generalizes the listed31-symbol alphabet: all widths31..38with these
used-head meanings are covered. Delta=(49+72)%83=38 guarantees no doubles
for these widths. It is a proposed explanation, not an established reason
for the actual no-doubles observation. Sevenextra heads31..37are UNIDENTIFIED.
Do not silently assign digits, punctuation or language to those slots.

| Case | Native result | Native seconds | Workers with conflicts |
|---|---|---:|---:|
| control | SATISFIABLE | 56.680733 | 16 |
| actual | UNSATISFIABLE | 15.376596 | 16 |

Exact source key AND all1036input heads recovery gate:True.
Actual native run:True. UNKNOWN/different compatible source key
does not pass that gate. An UNRUN actual formula is not a target negative.
Native UNSAT would be scoped evidence without a checked proof, not a cipher,
English-language, nonce-role, allalphabet or allparameter exclusion. A SAT
fit would still need meaningful plaintext/prediction for a solution claim.

A DIRECT physical contradiction independently confirms the target negative:
E1raw4and raw13are BOTHcard62. The guessed input at raw4is18. Fixed updates
at raw[4:13), heads[18,30,8,18,30,19,7,4,30], put that card at position51
before raw13. The next read requires head51, outside[0,38). A separate
single-card recurrence AND explicit83-card array replay agree at every
step (obstruction.json). No root key, nonce assumption, B6guess, other panel
or SAT proof is needed for this contradiction once those inputs/update
semantics are assumed. It would require K>=52, incompatible with delta38's
universal-no-doubles K<=38. This is a conditional exclusion of that word/
head/update combination, not of English or the general cipher family.

| Formula | Variables | Original core clauses | Total clauses | Guessed inputs | Derived root positions |
|---|---:|---:|---:|---:|---:|
| control | 663113 | 3238095 | 3238239 | 60 | 12 |
| actual | 663117 | 3238151 | 3238295 | 60 | 12 |

The full generic standalone N902physical/causal/partner-uniqueness/short-
reference code is byte-identical. New units:60specified inputs and84bits
for12root positions derived from the SAMEguesses via N898's first-partner
theorem. No new variables/operations, target nonce-position hints, arbitrary
root completions, long reference paths or additional language constraints.
The actual initial deck remains arbitrary apart from those conditional pins.

Tiny calibration checks EVERY25560root permutations of8fixtures against
the physical SAMEconditioned predicate and independent SAT-projected sets:
counts[24,0,1,2,18,600,120,0]. The last has deliberately contradictory
input units. Root pins independently derived with stationary origin slots;
all clauses/states/metadata reconstructed. Unconditioned old keysets are
not falsely expected to survive an explicitly imposed plaintext restriction.

One seed905000 source: N904profile5's12bodybindings and9chosen nonce slots
fixed SOURCEONLY; remaining62root labels uniformly shuffled ONCE. Known
source prefix matches all69actual specified nonce+body outputs. Shared
source opening structure matches all36actualpair LCPs; random safe distinct
sibling heads preserve those starts, fixed crib edges first. Unknown shared
source words/protected flags are NOT transferred as target assumptions.
Independent stationary source generator reconstructs root/random choice
sequence/ALL1036heads, then every physical and reference state and clause.
All83BODYlabels/38BODYheads/noBODYdoubles. No source repair/resampling.

Before native BOTHfull formulas' entire clauses/units/states reconstructed,
complete fullsource known assignment verified, and source trie/69knowncells/
all root/key/word/ciphertext hashes checked. Source certificate is not key
recovery. Initial tiny preflight passed a tuple to the inherited list-based
assignment extension and failed; fixed ONLY list(key) in preflight before
full source generation/native. Initial file/setup record retained; no model,
inputs, budget or source selection changed.

Pinned Painless/Kissat4Horde16workers/12CPU24GiB600soft660outer for control
and conditional actual. Native tiny SAT/UNSAT/resyncSAT10soft30outer smokes
passed. Observed control56.680733s, soft overrun
0.000000s. No external stop/OOM/retry/timer
extension/portfolio change; terminal state and all16worker conflicts audited.
Non-deterministic sharing prevents general performance/timing claims.

Full sole data/corpus.json1036 used; all actual data previously exposed.
This is retrospective conditional testing, no blind holdout or significance
from N904's selected profile. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Exact input/key/word/source/code/unit hashes in manifest.json/audit.json.
Coordinates raw0based/header-inclusive/half-open. Other parameter scopes
unchanged. No historic key, plaintext, language or solution established.

Commands: uv.exe run --no-project --with python-sat==1.9.dev22 python -B
experiments/naugam_content_full/preflight.py, run.py, check.py, report.py.
Keep terminal artifacts unchanged; do not replace a failed word hypothesis
and count the replacement as success.
