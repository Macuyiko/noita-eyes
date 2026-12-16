# Catalogue provenance

Trusted classification: [SmallGrp package](https://gap-packages.github.io/smallgrp/)
and its [classification coverage documentation](https://gap-packages.github.io/smallgrp/doc/chap1.html).
Independent table checks do not reprove classification completeness.

Official container source: https://github.com/gap-system/gap-container

Same previously retrieved immutable core image as N804:
`gapsystem/gap-container@sha256:b93bd242335adf5d0fc575e8e9d1bda840e711ff133b528722deb8b43f9fc66a`.
Observed installed GAP4.10.2/SmallGrp1.3, NumberSmallGroups75/78/81=3/6/15.
No claim these are the latest versions. Export ran locally with network disabled;
only this experiment directory was mounted. No target corpus was mounted.

Re-export using docker run with this directory mounted at/work, --network none,
and command gap -q -b -A /work/export.g. The two inherited GAP lambda/global
syntax warnings did not prevent exit0; every exported table passed independent
axiom checks. Raw catalogue and export script are retained and hashed.
