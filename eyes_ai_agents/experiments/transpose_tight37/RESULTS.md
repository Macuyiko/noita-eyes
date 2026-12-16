#37remains open after tight-graph connectivity

The user's alphabet clarification is incorporated:37is a live candidate,
not an excessive alphabet or a reason to discard the moving-circle model.

At exactly37input cards the N255lambda2bound is tight. Every true key edge
must have zero reduced cost under the certified optimal dual. Nine vertices
have non-tight diagonals and therefore must be non-input cards in this case.
All46non-input cards would need to form ONE cycle in the tight offdiagonal
graph, containing those nine forced vertices.

Both first-cell framings pass this necessary connectivity check:
- h0has one eligible strongly connected component of69vertices;
- h1has one eligible component of70vertices.

Neither37case is excluded, nor is an actual circle/key constructed. Existing
optimal assignment witnesses have29and24diagonals respectively, with multiple
cycles; they are not the required37selfloops+one46cycle. Strong connectivity
does not prove the required length/vertex subset cycle exists.

The N255controls already exclude37by their original dual cost; the physical
26input plants have slack at37, so deleting all non-tight edges would have
been invalid. They correctly remainUNKNOWN_SLACK under this procedure.

Before actual, two6vertex matrix fixtures with optimum10are exhaustively
checked against all6!assignments: a single4cycle survives, two disjoint2cycles
fail the single-cycle requirement. These are abstract matrix fixtures, not
physical source ciphertext. Global vertex renaming preserves the actual result.
Independent reachability closure vs producer DFS reproduces all components,
forced sets, dual costs, fixtures and current dependency hashes. AuditPASS.

Model unchanged from N255:83card shared-reset adjacent swap, fixed input set,
fixed nonzero shift; both first-cell policies. No language, source, keyword or
front-card feedback variant added. Full1036corpus hash/count bound; reused
688/679prefix matrices and348reserve unused. Raw0based/headerinclusive/halfopen;
all data previously exposed. Necessary geometry only, not key compatibility.

Exact hashes in result.json/audit.json. Commands:
`uv.exe run --no-project python -X utf8 -B experiments/transpose_tight37/run.py`
and correspondingcheck.py. No plaintext, mechanism or key recovered.
