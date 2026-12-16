# Direct body BWT fails exact roundtrip under numeric collation

None of the18tested last columns is valid ordinary cyclic BWT output under
the canonical numeric0..82sort order: all nine intact panels and all nine
bodies with firstcell removed fail for EVERYpossibleprimaryrow. In total
2063primary possibilities were checked on actual, identically on control.
This is a format incompatibility, not merely unreadable inverse output.

Every panel therefore fails both h0andh1, even with a free primary index;
the two explicit h1header conventions (rawfirst or rawfirstminus1) also fail.
No header-selected valid body exists to render as a candidate plaintext.
First-cell function, language and character alphabet size were not assumed.

Model is exactly one natural numeric-collation cyclic BWT per panel/explicit
body. Unknown alphabet order, joined/reordered panels, additional substitution,
MTF/run coding or other compression stages remain outside scope. In particular,
the documented BWT construction yielding!Fi does not establish that the bodies
use this same primitive directly. No generic BWT/compression exclusion follows.

## Periodicity handled explicitly

The acceptance test is exact forward reconstruction of the last column AND
the decoded string at its requested sorted-rotation row. It does not demand
oneLFcycle or demand that a duplicate row use its first index.

All1092three-symbol strings of lengths1..6roundtrip, and every primaryrow in
each valid column is accepted. Constant000000has sixLFcycles;012012has two;
both valid periodic examples pass with nonfirst duplicate primary rows. A
knowninvalid lastcolumn(0,1)rejects bothprimaryrows. Eighteen full-shape random
83symbol true-BWT plants recover their complete supplied strings at known
primary indices. These are exact format mechanics, not language/key recovery.

Independent checker uses occurrence-labelled LF inversion instead of iterative
matrix reconstruction, and modular-index forward rotations instead of tuple
slicing. Invalid reconstructions may differ between inverse methods; their
exact forward-validity decisions match at every tested primary. It reproduces
all2063actual/2063control statuses,1092tinyfixtures,18plants, periodic duplicates,
header conversions and current corpus/control/code/plan/result hashes. AuditPASS.

The N242context/copy/bigram control also has0valid columns among18; this is a
same-budget mechanical comparison, not a statistical null or significance
claim. No order/sentinel/codec variant was added after outcome.

Full1036sole corpus loaded; h0allcells, h1bodies1027plus9explicitheadercells.
Whole-column exact test with no prefix split; all target data preexposed.
Raw0based/headerinclusive/halfopen. Primarysortedrow coordinates0based,
except explicitly converted1basedheader-minus1 convention. Primaryrow
coordinates are not raw ciphertext positions. No ciphertext replaced/cropped.

Commands:
```
uv.exe run --no-project python -X utf8 -B experiments/body_cyclic_bwt/run.py
uv.exe run --no-project python -X utf8 -B experiments/body_cyclic_bwt/check.py
```
Result SHA256402998e60592a321a4b4e6ab313f727f55888b8e7695c3aa381d27b4e8bb6e9c.
Exact other hashes and complete format statuses in result.json/audit.json.
No plaintext, cipher mechanism or key recovered.
