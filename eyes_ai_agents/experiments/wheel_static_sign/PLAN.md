# Whole-corpus support with fixed directions at read slots

Check all 26 opposite-step settings at widths 27 and 37 left by N1195.
Use the full corpus, either raw-0 framing, arbitrary common chart, common
reset, and one fixed direction per slot. No plaintext ties are assumed.
Read with a translating anchor and advance by either signed step. The
opposite convention is equivalent by reflecting the wheel and window.

Use the N1081 prefix-tree and alternating-matching ideas at the actual
widths. Extend their projection by allowing each direction only through
its own set of possible physical read slots. Propagate independently
valid anchor ranges backward, chart rank supports forward across panels,
and fixed directions when an observed edge has only one slot and sign.
Then test each possible sign for every still-unassigned slot individually.
A proved inconsistent sign removes that option. Unknown signs still act
adaptively in the relaxation. Use at most 16 propagation rounds on the
base and eight per unary probe. No search after unary probes. Record cap
and elimination separately. Stop on an empty domain or Hall failure.

Use all 26 known N1195 plants with their identical exposed prefix topology,
the same projection and probe budgets, and no true key hints. Check that
the planted chart and every true bit survive whenever applicable. Exhaust
tiny matching/state controls and independently recompute all target
exclusions or forced signs using ordinary sets. Retain the budgets,
scope, receipt hashes and target witnesses. This tests a relaxation and
does not claim key recovery or prediction. The only target corpus is
data/corpus.json. All target data were previously exposed.
