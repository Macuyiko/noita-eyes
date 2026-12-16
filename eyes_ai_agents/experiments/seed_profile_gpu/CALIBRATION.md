# N113 completed calibration audit

Cipher remains unsolved. Target/control campaign is still running.

| Mode | Plant | Prefix correct /679 | Reserved correct /348 | Gate |
|---|---:|---:|---:|---|
| English with spaces | 0 | 679 | 348 | True |
| English with spaces | 1 | 679 | 348 | True |
| English letters | 0 | 62 | 32 | False |
| English letters | 1 | 679 | 347 | True |
| Finnish with spaces | 0 | 677 | 345 | True |
| Finnish with spaces | 1 | 678 | 347 | True |
| Finnish letters | 0 | 675 | 344 | True |
| Finnish letters | 1 | 671 | 344 | True |

Both plants must pass. English with spaces and both Finnish modes qualify; English letters does not. All seven passing plants recovered the exact private deck identity. In the failed English-letter plant the true deck placed566 (zero-based) in screening, outside the frozen top256. Its known true mapping has a better training score, so this is a recovery failure, not a model exclusion. No pool expansion or retry was made.

Independent audit covered700728literal rank cells and1904454full saved-map profile scores. Resource/prose family was previously exposed; keys/carriers are fresh. Scoring/alphabet/seed-range/reset/update assumptions remain conditional hypotheses.

Calibration artifact SHA256: 4810c7bd02888ebba0f272573c186b9bdb8263acec54630d31ee5a9d4fc6239e
Checker SHA256: c074a02db065c28b46862ce51b23ed001ce6b718be13e6594e45d41ce2efba0e

The English-with-spaces target output has been inspected in full and is incoherent. Its16fixed raw-renaming controls and both Finnish target/control sets remain in progress. No target/control conclusion is claimed here.
