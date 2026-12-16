# N154: support exchange plus whole-ordering moves escape N153fixed points

Both exposed N153synthetic candidates improve when one support residue and the
entire ordering can change together, with all panel offsets frozen.

| Case | Old prefix violations | Neighborhood minimum | Support exchange | Ordering positions changed |
|---|---:|---:|---|---:|
| Original |86|83|43removed,76added|33|
| Renamed conjugate |95|88|28removed,74added|25|

There are10and76strictly improving exchanges. Original support size36 gives
1692exchanges; conjugate size37 gives1702. Including one unchanged-support
assignment per case, all3396choices were evaluated in1.092164seconds. Candidate
selection used prefix cost only. No offset changed, descent was not iterated,
and no suffix/source-key accuracy was evaluated. The old truth/suffix results
were already exposed; this is not fresh recovery or a repair of N153's failure.

Independent scalar cost matrices and exact assignment dual certificates verify
every3396optimum/22834704dual inequalities,4608tiny exhaustive assignment cases
and three damaged cost/key/coverage artifacts. These minima hold only in this
fixed-beta, fixed-cardinality, single-exchange neighborhood at the two frozen
keys. They are not joint global minima or recovered historical keys. The related
conjugate is not an independent statistical negative or a second independent
source. Different natural neighborhood sizes follow the same exhaustive rule
and common1703call bound; no statistical significance is claimed.

This supplies concrete evidence that support and ordering must sometimes move
together to improve the tested objective. A fresh complete recovery method
using that information would still need a separate protocol and recovery gate.
Neither better synthetic prefix scores nor an optimizer's exact local blocks
identify the Eyes mechanism, key, plaintext or language.

Producer and independent audit completed normally (exit0); no600s safety bound
was reached, no retry or live-process replacement. Exact input/key/code/proof
hashes are in report.json/audit.json/dual_certificates.json. NumPy2.5.4/SciPy1.18.1
local assignment primitive; independent checker imports no native optimizer.

Soleactualcorpusdata/corpus.json/full1036unchanged SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276;
only fullshape/hash, not actual fitted values.688syntheticprefixcells percase,
348suffixunused. Zero-based/header-inclusive/half-open coordinates. N151/N153
recovery failures remain unchanged. No actualcipher fit or solution is claimed.
