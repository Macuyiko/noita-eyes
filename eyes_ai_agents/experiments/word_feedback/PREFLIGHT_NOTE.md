The original preflight terminated at its runtime-probe assertion, before the
fixed-key solver and all inference jobs. Its original wrapper did not persist
the two probe records before asserting, so their individual outcomes and cause
of failure are unavailable. stderr files were empty. This is a preflight
failure, not a cipher result. Original wrapper/preflight sources are retained.

Separate diagnostic probes with two-second children subsequently returned the
expected WALL_LIMIT and MEMORY_LIMIT, both reaped. These different-duration
diagnostics are not substitutions for the original probes. Added ONLY a receipt
write before the assertion, then reran the unchanged original ten-second probes
with the original thresholds. No limits or cipher model changed. The rerun's
actual results are in runtime_probes.json/preflight.json; do not infer its
success from this note. No first-probe records have been reconstructed.

The logged rerun FAILED: the memory probe hit its wall limit, with only about
0.9MB private commit observed. Inspection showed uv's venv python.exe was a
launcher spawning the real base interpreter; the monitor was watching that
launcher. Both tiny probe children were confirmed gone via process inventory
after their ten-second lifetimes. No cipher inference or fixed-key solver had
run. The failed receipt and wrapper are preserved separately.

Corrected only the process wrapper: launch sys._base_executable directly with
the parent environment's site-packages on child PYTHONPATH. Keep original
probe durations/thresholds and all solver/model budgets unchanged. Add worker
PID/executable receipts to verify the monitored PID is the native solver process.
This is a required safety correction, not a successful original preflight or
an inference retry. Subsequent receipts determine whether the corrected gate
passes. Earlier unrelated experiments have not been reaudited here.

The corrected original runtime probes passed. The fixed-key worker then exited
before solver entry: installed OR-Tools9.15's pybind model proto lacks the assumed
SerializeToString method. Original worker, failed receipt and traceback retained.
Replaced only artifact export with the installed CpModel.export_to_file API.
No solver had run, no cipher-fit outcome changed, and budgets/model are unchanged.
Rerun the complete preflight; this note does not assert that it passed.
The original receipt's fallback PARENT_STOP label was coarse: this specific
failure was a worker API error, with no watchdog activation.
