# Enumerate and freeze initial-deck uncertainty

Same known-chart/common-reset model as N646/N647. Build sparse CP on673
training cells, no PT ties/language/input cap beyond66 heads+5 staticaux.
Enumerate projected initial-deck solutions by forbidding each complete
13-variable initial-position assignment after a witness. Do not pin the
original deck or use known inputs to select candidates.

Budget per source:60 total wall seconds including builds/solves,128
distinct decks, ORTools9.15.6755 one worker seed646. Final INFEASIBLE
means solver-reported enumeration complete; caps/UNKNOWN are incomplete.
No retries, uniqueness claims from partial lists or first-key selection.

Inspect exposed N647 source647000 with supplied recovered chart as a
post-evaluation diagnostic. Four fresh known-chart sources648000..3 use
pinned N644 generator. Same673 train/363 reserve split. Freeze the whole
key set and hash before reserve decoding. Filter only by ability of each
frozen key to decode all reserved ciphertext; generate no replacement keys.
Compare consensus with known input codes only afterward. Report train
consensus, frozen reserve validity and remaining-key consensus separately.

This is retrospective ciphertext-only disambiguation, not blind forecast
from a single frozen key. N647's failed gate remains unchanged. No actual
Eyes chart search is admitted. Source/key/input/code hashes recorded.

Preflight all84 exposed tiny cases: compare entire enumerated initial-key
sets against independent exhaustive physical decks at n3..5. Independent
audit regenerates sources, replays every key, freeze and consensus/filter
decision. Large enumeration completeness is native-reported, not an
independent proof. All1036 target cells exposed, used for lengths only.
Coordinates raw zero-based/header-inclusive/half-open. No language/solution.
