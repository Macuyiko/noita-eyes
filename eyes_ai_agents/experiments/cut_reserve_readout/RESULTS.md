# The frozen 40-eye key yields unusually many read symbols

The frozen N560 key physically decodes raw[1:41) in all nine
panels. After counting each shared prefix edge once, 251 reads
use 38 distinct slots. Nine reads repeat the previous slot.
Any fixed injective character mapping preserves these counts.

| Measurement | Frozen key | English controls | Finnish controls |
| --- | ---: | ---: | ---: |
| Distinct symbols | 38 | 23–30 | 21–27 |
| Occurrences outside the most frequent ordinary types | 33 / 21 | 0–3 | 0 |
| Adjacent doubles | 9 | 0–11 | 15–38 |

The ordinary inventories are 27 types for English and 30 for
Finnish, counting a space. Even the best injective mapping puts
at least 33 English-profile or 21 Finnish-profile occurrences
outside those inventories. Digits and punctuation were retained
in the reference text. None of the 256 controls in either
language reached the observed diversity or outside-type count.
Those controls are stitched book excerpts with the exact prefix
tree and context-matched forks. They do not represent every
kind of plaintext, and no language likelihood is inferred.

Independent literal forward replay reproduced all nine slices
and the 251-edge counts. A global slot renaming preserves the
measurements. The corpus and key were exposed. Raw positions
are zero-based, header-inclusive, and half-open. This weakens an
ordinary injective character reading of this particular witness.
Other keys, languages, and symbol units remain open.
