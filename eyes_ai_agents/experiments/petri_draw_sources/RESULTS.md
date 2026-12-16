# N109: explicit draw and generator semantics, no Eyes pipeline established

Three original source files were read as inert text: main.cpp, random.cpp and
random.h from gummikana/MonteCarlo_NoMoreMoney at abbreviated ref18686cf. The
random files retain their Petri Purho copyright/license notices. No source was
built, executed or imported, and no actual cipher cells or seed/key fits occurred.

Source observations:
- DrawACard samples an index0..size-1, returns that card, replaces its slot by
  the final card, then pops the vector. Empty deck returns0.
- The source-default Random branch calls Global_LGMRandom. The local C-rand and
  fast-rand defines are commented; external build flags are not inspected.
- Global_LGMRandom uses Schrage16807/127773/2836/modulus2147483647 and returns
  state*4.656612875e-10. The header's inclusive integer draw truncates
  (high-low+1)*Next(), then adds low. Explicit SetRandomSeeds exists, while static
  initialization seeds from time(NULL).
- The actual program simulates an11-card binary deck and interleaves die rolls
  on the same generator before conditional card draws. It does not generate an
 83-label shuffle, set a small fixed seed, implement a cipher update, or read text.

One can adapt the draw primitive into a deterministic83-label permutation by
supplying a positive seed, numeric labels, source-default PMbranch, strict
binary64 draw scaling and no intervening draws. Every one of those adaptations
must be explicit in a NEWconstruction hypothesis. In particular, a16-bit seed
range, move-to-front update, homophonic alphabet or Noita key does not follow from
this program or the user's developer-attribution transcript. This is not the
CardCreator std::random_shuffle pipeline from N72.

Access accounting: three web requests failed (two cache misses and inaccessible
commit metadata). Three ordinary HTTPS attempts then failed sandbox DNS. A
separate retry was required by the session's sandbox instructions and requested
escalated network permission: SAMEthree raw files, all200,21747total bytes.
Total9requests, not success within the original six-request budget. Original
failures and RESOLUTION.md are preserved. No TLS bypass, redirects, login or
contacts. The full commit could not be resolved; byte hashes bind the content
served under the abbreviated ref, not a full git-tree/history/author identity.

Source URLs:
- https://raw.githubusercontent.com/gummikana/MonteCarlo_NoMoreMoney/18686cf/Source/main.cpp
- https://raw.githubusercontent.com/gummikana/MonteCarlo_NoMoreMoney/18686cf/Source/random/random.cpp
- https://raw.githubusercontent.com/gummikana/MonteCarlo_NoMoreMoney/18686cf/Source/random/random.h

register.py checks acquisition hashes/byte counts, literal source contexts and
preserved DNS failures; bindings pin all receipts/code/report/source bytes.
This is source integrity/inspection, not independent source semantics or
creator/Noita authentication. Full actual1036 corpus remains unchanged SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Positions remain zero-based/header-inclusive/half-open; no cryptographic claim,
decoder, language, key, plaintext or solution established.
