# N2320 | String origins of the initial state

Exposed retrospective exact-match test. The sole target is 234899046 at the start of N2316 before the first shuffle draw. No discarded draws or fitted constants. Nothing in the source review establishes a particular string-to-state convention.

## Source evidence

The keyword and constant scan in seed_sources.py checked 23 public gummikana project snapshots. 16 supplied 1,992 matching-extension files including repeated code. Seven supplied none under the filters. See seed_sources.json for file counts, aggregate hashes and hit locations. Five peripheral snapshots use HEAD. This is a scoped search, not an exhaustive audit of history or private Noita code.

- [poro checksum](https://github.com/gummikana/poro/blob/217562cf79fab3b9263bddef0f11ad5b4b40a8d9/source/utils/checksum/cchecksum.cpp) returns text. The header defaults to 32 characters. Test the literal decimal digits anywhere in those 32 characters and as a separate speculative 9-character output. Signed char, UTF-8. Raw packed bytes cannot encode 0x0E004666 because the output alphabet is printable.
- [devlogger](https://github.com/gummikana/devlogger/blob/c456a679d596cf35b80f139d9b28ed9b02dccc4b/fetch_daily_screenshot.php#L19) checks length and MD5 for changes. We guessed first or last 4 digest bytes in both endian orders. No project evidence for this reduction.
- [GridPointHashToInt32](https://github.com/gummikana/poro/blob/217562cf79fab3b9263bddef0f11ad5b4b40a8d9/source/utils/infinitegrid/cgridpoint.h) packs two coordinates. Canonical unsigned 16-bit pair (3584,18022). No standalone 18022 in scanned text formats.
- CRC32, FNV-1a, djb2 addition and base-31 starting at zero were speculative comparisons only. Excluded third-party mail library code from attribution.

## Test

Run uv run --no-project --with numba python -B experiments/seed_strings.py. All nine complete N2316 messages including the trailing space plus variants. Paths, names, stems, translation fields, quoted strings, words, lines and case variants. Strings limited to 8192 characters. Original 238 handpicked and message-derived strings plus 201978 asset strings and 391027 variants give 593243 unique UTF-8 inputs. File MD5 additionally covers all 15027 non-Git asset files as raw bytes. No unpacking or OCR. Integer outputs tested directly, with high bit cleared, modulo 2147483647, and as negative signed 32-bit representatives congruent to target. Known abc vectors and independent checksum reference controls passed. No hits. Input and key provenance in seed_strings.json and amon_replay.json.
