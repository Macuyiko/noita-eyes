# Execution state

Preparation completed exit0,32tiny preflights,8source datasets, runtime
NumPy2.5.4/SciPy1.18.1. Two pinned-package worker launches failed before fitting:
uv could not persist its interpreter metadata in sandbox cache (Access denied).
Sessions5422/5074 were polled terminal exit1, before any worker fit output existed.

Developer-required escalated reruns used the same exact commands/inputs/budgets.
Approved original session95613 and conjugate session52428 completed normally,
both explicitly polled terminal exit0/reaped. Fit reports retain9.9333823 and
8.0262651seconds, complete requested counters; no timeout/parent kill/restart of
live jobs. Initial uv failures are not counted as cryptanalytic failures.

Independent checker exit0. A later explicit fixed-point check on the already
frozen selected profiles found unchanged last-block inputs. Added this assertion
and summary to the audit and reran checker exit0; no fit/key/selection changed.
Remaining6fits and all actual/control Eyes fits unrun after failed firstpair.
No processes remain; full solving goal remains active, not completed/excluded.
