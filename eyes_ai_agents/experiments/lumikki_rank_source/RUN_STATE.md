# Execution record

Producer completed, exit 0: 36 actual cases and the same cases for 16 global
renamings; finite all-offset scans, no search timeout. Report retains 15,561,410
actual starts, 794 prefix survivors and zero full survivors.

Initial checker source SHA256
e520ea8d7fdbcccd55b09deb855cfe5d14bc5bc18933b6be30bca8022fab3d0f
stopped with `LookupError: unknown encoding: utf8-sig` before source analysis.
After confirming no live process or audit output, a replay reproduced exit 1.
Only encoding alias spelling was corrected to `utf-8-sig`. Producer artifacts
were retained. Corrected checker exited 0 with
PASS_ALL_SOURCE_WINDOW_RANK_CONFLICT_CERTIFICATES; audit.json pins its code and
the producer/report/source receipt. No unsuccessful search was relabelled.

First baseline verification rejected the registration status EXCLUDED_SCOPED,
which is outside the existing ledger schema. Corrected only N146 status to
OBSERVED and its ledger hash pin; scoped exclusion remains in the scope field.
No verifier or experiment result changed.
