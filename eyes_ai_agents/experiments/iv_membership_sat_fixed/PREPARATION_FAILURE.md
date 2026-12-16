# Preserved pre-worker preparation error

First corrected-run prepare command exited1: a new path variable `old` was
later replaced by the already-existing dictionary for the N183 source report.
The final provenance binding attempted `old/'worker.py'` on that dictionary.
Frozen job files had been written, but inputs.json did not exist and no worker
was launched. A subsequent run command exited1 on that missing input; no
native calls, fit or budget consumption resulted from either command.

Original prepare code retained as prepare_before_path_fix.py. Correction
renames the provenance path to failed_run, and permits already-created job
files ONLY when their bytes equal the same deterministic frozen job payload.
No job is overwritten, seed replaced, model/worker/encoding changed or output
from a native search reused. The corrected preparation revalidates every job
before writing inputs.json. This setup failure is separate from preserved
N190's logger failure and must not be counted as clean initial setup.

The first path-corrected preparation also exited1 at its strict byte guard:
the original Windows text writer used CRLF, while the new expected payload
used LF. No file was changed and no worker launched. Expected serialization
now explicitly uses os.linesep to match the ORIGINAL write_text bytes. This
does not normalize/rewrite the existing files or accept a different payload.
