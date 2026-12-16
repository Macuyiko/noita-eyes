# N44 pre-evaluation fixture recipes

All fixture RNGs use `seed(role,i)` from the frozen N44SHA256namespace. These
recipes are frozen before any new preflight or full-pipeline outcome. Fixtures
are calibration data, not substituted Noita corpora or claimed plaintext.

- Run the unchanged N34`run.preflight()` and independently audit its returned
  original fixtures/scalar model. It performs only short/budget fits, not N34's
  old full plants/target or a new full-language trial.
-64`preflight-mechanics` fixtures: degree5for even i,7for odd i; uniform initial
  deck;3distinct nonzero active ranks;2panels lengths17/19uniform active inputs.
  Gauge by smallest raw label other than H, then verify physical/token/IDreplay.
-64`preflight-masked` fixtures:3IDpanels lengths17/19/23; prefixes uniform IDs
 0..19and suffixes uniform IDs-1..25; random bijective26letter map; common mask
  independently retains70%of own-supported cells. Case0uses only prefix-seen
  suffix IDs and retains all supported cells (full-known score identity);
  case1has an all-false common mask. Generate rows, mapping, then mask draws.
-16`preflight-unknown` fixtures:3panels lengths15/17/19with prefix IDs0..3,
  suffix cells alternating unseen ID9and sentinel-1. Even a complete random
  computational map must display every suffix cell as '?'.
-16`preflight-controls` fixtures: each contains3independently generated physical
  degree83views, tops H=0,1,2. Per view sample other82initial cards,26nonzero
  active ranks, then3IDpanels lengths27/29/31, prefix IDs0..19/suffix IDs0..25.
  Replace the first suffix rank of each panel with the smallest inactive nonzero
  rank (outside-mask unknown). Normalize by smallest raw label other than H.
  These3views are component fixtures, NOT3keys for one shared raw ciphertext.
  Apply conditional control indexi, verify every mask/presence/histogram-shape/
  equality/physical-replay property and common intersection. Separately detect
  nontrivial single-global-IDrenamings and identity as degenerate, not good nulls.
- First3-view component fixture: run each candidate's map with3restarts x37
  proposals, total333per pool, and independently audit/replay all schedules and
  prefix selection. Repeat on its transformed pool, with matched work. A zero-
  second pool deadline retains UNKNOWN/zero fits. These are short unit fixtures,
  not full-sized plant selection or shortcuts in the actual8x250,000budget.
- Before fits, check all8Shelley passages/keys, direct domain-separated seed
  reconstruction, all new-key pairwise/N41/N42hash overlaps and dependencies.
  Record every source/coverage issue without retry or replacement.

New full plants and target/control budgets remain exactly those in PROTOCOL.md.
No fixture outcome may change the joint selection, source, mask or fitting rules.
