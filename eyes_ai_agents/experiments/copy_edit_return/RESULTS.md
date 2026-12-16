# Short edits do not produce a known-map return

The four preselected isomorphisms do not immediately resume under their frozen
symbol maps after skipping up to three cells at the right boundary on either
side. All 28 cases stop before one successful prediction. Exact counts and
source cells are in result.json; audit.json independently checks every boundary.

This is weaker than rejecting copy-and-edit. Some boundary source symbols were
absent from the seeds, so the frozen maps cannot predict them. Those cases are
UNKNOWN, not contradictions. Other cases directly predict the wrong symbol.
There is no demonstrated return, and no reason from this check to pursue these
particular short edits. A changing substitution, longer edit, or copied
plaintext under a different cipher remains open.

The seeds were previously selected/inspected. This is retrospective evaluation,
not a blind discovery or four independent replications. Six synthetic inserted
continuations recover all 20 known-map predictions; six deliberately wrong
first predictions are detected. A global numeric relabeling preserves all 28
outcomes, as required; it supplies no statistical evidence for the hypothesis.
No plaintext, key, mechanism, or language was recovered. No language scoring,
new map entries, gap expansion, or follow-on fit was performed.

Commands: uv.exe run --no-project python -B experiments/copy_edit_return/run.py
and uv.exe run --no-project python -B experiments/copy_edit_return/audit.py.
The plan gives the complete scope, exposure, recovery, budget, and coordinate
conventions. Result and audit receipts bind input, plan, code, and frozen maps.
