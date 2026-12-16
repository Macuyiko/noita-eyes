# Independent checker parser failure and explicit resolution

Original check.py exits1 at its63field count assertion, before validating target
records. The CSV has TWOempty header names (key column and a later spare column).
Python DictReader using those literal names overwrites the key column, yielding
zero selected fields. This is a checker parser error, not a source result.

resolve_check.py preserves check.py unchanged and writes check_resolved.py with
ONEexact parser replacement: consume the header, require exactly one English
column, then give every column a unique positional alias for DictReader. The
source key remains column0 and English remains its explicit original en index.
No field filter, normalization, ciphertext/model, rank logic, result, budget or
claim changes. Receipt binds both scripts, exact replacement, source header and
original failure scope. Passing the resolved checker is not relabeled success
of the original checker. The original producer and report remain unchanged.
