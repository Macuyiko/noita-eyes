# Post-run audit portability issue (N50 outcome unchanged)

The original `check.py` was run unchanged after the full N50 experiment. It
exited1 while opening a worker's recorded interpreter image:

```text
FileNotFoundError:
C:\Users\Seppe\AppData\Local\uv\cache\builds-v0\.tmpMyBno3\Scripts\python.exe
```

The original preflight had checked that image in its original uv environment.
The later audit environment no longer contained the temporary launcher. This
is an unavailable original dependency PATH, not a native UNSAT result, a failed
recovery gate repaired into success, or evidence that the recorded hash changed.

The original checker, worker, parent wrapper, protocol and all outcomes remain
unchanged. In particular seven eligible plants timed out and plant2failed the
frozen83label prefix-coverage prerequisite. No target/control fit was admitted.

`audit_portable.py` is a SEPARATE post-run verification entry point. It delegates
all original source/Boolean/CNF/physical/process/admission checks unchanged.
Only dependency-file resolution may differ: if an original path is MISSING,
a file in the current pinned environment may stand in only when its actual
SHA256 EXACTLY equals the worker's recorded original SHA256. Existing paths
with different bytes fail rather than being substituted. Every missing path,
expected hash, replacement path/hash and provenance limitation is recorded in
a separately named report. Original job metadata is never rewritten.

The original missing path is not claimed to exist or to have been restored.
Byte-identity supports the dependency content check, not independent historical
execution authentication. No native solve, refit, larger budget or candidate
selection is authorized by this audit. Failure to find an exact replacement
keeps the provenance check unresolved rather than blessing another version.
