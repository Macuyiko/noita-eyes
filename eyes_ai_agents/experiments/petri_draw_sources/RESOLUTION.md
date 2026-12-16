# Required sandbox-network retry, separate acquisition phase

The three web requests failed (two cache misses and an inaccessible API URL).
The three ordinary HTTPS source attempts then failed DNS resolution inside the
sandbox. The original six-request budget is exhausted and those failures remain.

The session's developer permission instructions explicitly require retrying an
important network command with require_escalated after likely sandbox DNS failure.
retry.ps1 is that separate authorized-access attempt for the SAMEthree source
identities/URIs, no extra search/source/model. It adds at most3requests (9total).
This is not relabeled success within the original six-request protocol; retain
all original receipts. No source execution, TLS bypass or login is attempted.
