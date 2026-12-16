# No valid direct five-role Morse framing

None of240 frozen configurations yields valid listed signals in all nine
panels. The configurations were120 bijections from the five eye states to dot,
dash, letter gap, word gap and padding, under two traversals: canonical trigram
digit order and physical row order. Each uses all3108 glyphs reconstructed from
the complete1036-cell corpus. No first cells are omitted; source row-end5 markers
are metadata and were not inserted into the signal stream.
Padding is explicitly ignored by the model, and panel end flushes the last code.

For188 configurations at least one signal run exceeds8 bits, the longest
listed official signal. The remaining52 configurations also fail the exact
dictionary test. The dictionary includes all letters (including accented e),
digits, punctuation and operating signals in ITU-R M.1677-1 Annex1 sections
1.1.1-1.1.3:57 named entries/55 distinct codes because two are aliases. No
language model, plaintext crib, key fit, header omission or best-prefix ranking
was used. Valid panel fragments are not promoted to plaintext.

This excludes ONLY the stated direct grammar under these two traversals.
Other Morse framings, national extensions, timing encodings, multiple-state
dot/dash assignments, different groupings, or other alphabets remain outside
the test. There is no broad Morse-family exclusion or recovered meaning.

The official PDF was downloaded directly after a web fetch timeout, extracted
with pypdf and rendered with PyMuPDF because Poppler was unavailable. Chart
pages3/4 (zero-based) were visually checked. The independent checker reextracts
37 letter/digit codes from the text chart, uses regex tokenization instead of
the producer's accumulating decoder, and checks every one of2160 panel grammar
results, invalid code/source glyph-index list, maximum code length, both complete
traversals and current source/code/input hashes. The punctuation/operating table
was visually transcribed; this is not an independent OCR proof of that table.

All120 supplied role assignments recover the padded synthetic message exactly;
a nine-dot fixture fails while eight dots is valid. A global glyph relabeling
transports every assignment and result; this is invariance, not a null or
statistical evidence. No optimizer or timeout enters the exclusion.

All corpus data were previously exposed. Raw corpus positions remain zero-based/
header-inclusive/half-open. Failure spans and index lists in result.json refer
to separately named per-panel GLYPH-stream coordinates, likewise zero-based and
header-inclusive; padding indices inside a span need not be in its bit-index list.
No plaintext, key, language or historical construction was recovered.

Primary source: https://www.itu.int/dms_pubrec/itu-r/rec/m/R-REC-M.1677-1-200910-I!!PDF-E.pdf
Receipts source.json/result.json/audit.json, chart renders page-3.png/page-4.png.
Reproduce: uv.exe run --no-project python -X utf8 -B experiments/morse_roles/run.py
and uv.exe run --no-project python -X utf8 -B experiments/morse_roles/check.py.
