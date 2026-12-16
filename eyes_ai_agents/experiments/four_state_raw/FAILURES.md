# Preserved execution failures

The first driver invocation used a standard-library-only uv environment and
stopped on the ortools import, before model construction or any search.
The subsequent actual driver used pinned ortools9.15.6755. No data/model/budget
changed to address this environment error.

The first unary-counter proof representation in prove.py returned UNKNOWN for
actual after120.075879s and control after121.423502s (timer interrupt). Their
conflict counts were829817 and824884. Both wrote empty proof files containing
only a newline. The reporting step then raised FileNotFoundError when trying
to hash proof-check logs that correctly did not exist. There is consequently
no proof_result.json for that failed driver. No native job remains live and no
UNSAT or verification is credited to either timeout. Captured native receipts
are transcribed in failed_proof_receipt.json, explicitly identified as such.

The separate capacity-free encoding/proof is documented in CAP_SCOPE.md and
CAP_FREE_PROOF_PLAN.md. Its verified result does not change either original
timeout or the original37-input native-search receipts.
