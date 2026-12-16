# Bounded public-artifact provenance and storage-codec check

## Sources and limits

N10 independently retranscribes all supplied pixels, but does not authenticate
them. This follow-up uses only specifically discovered public source artifacts:

- Noita Wiki original PNG composites and their file-description revisions:
  https://noita.wiki.gg/images/1x-eyes-east.png?8e7167&format=original
  https://noita.wiki.gg/images/1x-eyes-west.png?220c6d&format=original
  https://noita.wiki.gg/wiki/File:1x-eyes-east.png?oldid=11536
  https://noita.wiki.gg/wiki/File:1x-eyes-west.png?oldid=12378
- Xkeeper0's published 2021 transcoder/constants gist, not executed:
  https://gist.github.com/Xkeeper0/a6eda18571ef889be291822c400cc6c8
  Content-addressed raw source:
  https://gist.githubusercontent.com/Xkeeper0/a6eda18571ef889be291822c400cc6c8/raw/6f06d4ca0e213bf4ec6cc89d33f358957a5f32a0/noita-eyes.php
- The discovered public mirror's same Git blob, SHA-1
  6f06d4ca0e213bf4ec6cc89d33f358957a5f32a0, via GitHub's blob API.

The wiki pages attribute the composites to LydianLights, uploaded 1 April 2022.
The gist API attributes its one revision to Xkeeper0 on 29 April 2021. These
are third-party hosted artifact/provenance claims, NOT verification against an
original Noita executable. No owned game build/hash or original extraction
trace is supplied. Identical mirrors must NOT be counted as independent
community observations. Licensing/attribution claims are recorded, not invented.

The old workspace has no Git history accessible at its root. Local image
metadata contains only generic WebP fields, and the supplied text/provenance
does not give the image source URL. Do not infer source independence from that.

## Fixed validation, no cipher/key search

Download/cache only these discovered URLs plus the gist metadata API. Record
exact URLs, redirects, content types, byte hashes and retrieval times. Never
execute downloaded PHP or any foreign research code. Verify both PHP copies'
Git blob SHA-1 as SHA1('blob '+byte_length+NUL+bytes) against the pinned value.
Keep originals and data/corpus.json unchanged; these are validation artifacts,
not replacement cryptanalytic corpora.

Compare each downloaded PNG with the supplied WebP at the full image extent,
without crops, using (a) decoded RGB bytes, (b) RGBA composited on white, and
(c) grayscale<128 raster. Record exact equality and differing-pixel counts for
ALL three definitions. Do not select a convenient rendering after comparison.
A byte/pixel-identical public visual antecedent supports a shared artifact,
not independent game observation or direct-copy direction.

Parse only literal [$low32,$high32] constants and $num++ section transitions
from the published get_message table, requiring all nine sections and every
assignment. Combine as N=low+2^32*high. Decode each word by writing its ordinary
MSB-first base-7 expansion, requiring and removing ONE trailing zero digit,
and mapping payload digits 1..6 to glyph/delimiter tokens 0..5. Concatenate
words in table order. Independently implement the published reverse-word /
LSB-extract / reverse-output algorithm; both must agree exactly. Re-encode
using original payload lengths and require every 64-bit pair to match.

Record payload lengths, discarded digits, token/row counts and any invalid or
unexplained token. Compare every rendered glyph row and every resulting full
triangle value with the canonical nine panels. All 1,036 canonical values are
checked; no masking/truncation or plaintext alignments are allowed. Coordinates
are zero-based, header-inclusive, half-open; word/token/row/pixel coordinates
are explicitly separately named.

## Recovery/capacity checks and interpretation

The published base-7 routine is a STORAGE codec, not established encryption.
Before conclusions, recover 32 seeded random token streams using 21 payload
digits per constructed 64-bit word (a safe universal bound), plus focused
glyph-row examples whose triangle values exceed 82 and contain adjacent
identical trigrams. This tests codec recovery/capacity, NOT a cryptanalytic
null or a p-value: counterexamples show storage decoding alone does not force
the observed alphabet or no-double property. No author intent is inferred.

Budget: seven fixed URL acquisitions (cached if present), no parameter search;
all nine published message tables; 32 random and two focused recovery cases.
Seed 2026102710. All source artifacts and target data were already inspectable;
no blind historical discovery. Any mismatch, network failure or invalid codec
assumption is reported, not repaired post hoc to claim success. Stop after
this bounded validation and append a concise ledger entry. A public constant
table matching the corpus improves traceability but does not supply an
authenticated build, mechanism, key, plaintext, language or puzzle solution.
