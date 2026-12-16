# N352: whole-word passages in three cached Grimm collections

No candidate prefix survived in any panel, source, or framing. This is an
exact negative for the frozen static ciphertext-label-to-word model and these
three normalized collections, not a general exclusion of word ciphers, Grimm,
or any language. No actual dictionary, source passage or plaintext was recovered.

English contains 102125 tokens, Finnish 66118, German 89319. All eligible
full-panel-length source starts were tested against only the first two thirds
of each ciphertext panel. Both raw [0:n) and explicit external-first-cell
raw [1:n) framings were tested. Different labels could mean the same word;
repeated labels had to mean the same word. There was no alphabet-size cap.
All 54 actual panel domains and 54 matched-budget N242 control domains were
empty. No joint search was needed; no timeout or UNKNOWN occurred.

The independent checker rebuilt words with a character scanner instead of
regex and directly checked all 9259962 candidate starts against their stored
first-conflict certificates. These are overlapping windows, not independent
replications. One matched control gives no significance estimate; it retains
counts, bigrams and repeated-fourgram multiplicities but not all longer structure.

Before the actual scan, two synthetic 83-word dictionary fixtures using all
nine full panel shapes retained every true offset, recovered a consistent
prefix dictionary, and predicted all 348 reserve words each. The checker
replayed those keys, source constructions and 16684 synthetic candidate starts.
Tiny exhaustive and repeat-conflict checks also passed. These are deliberately
supplied-source fixtures, not natural-language key recovery.

Corpus and all sources had prior exposure. The split was retrospective, not
a blind holdout. The actual prefixes failed, so there was no actual suffix
prediction or suffix-based model selection. No sources, tokenizers, cribs or
exceptions were added after evaluation. No additional source sweep is proposed
on the strength of this result.

Exact input, source, producer and pre-search plan SHA256 values are in
result.json. Full dictionary keys and frozen-prefix hashes are retained in its
calibration records. Certificate files cover every eligible source start.
Result SHA256: dec2031d024585aafe686f4fd74d2953b0b3793b0a2bb48643e78358349e878f.
Independent checker SHA256:
552c0b0524fcde45c690c87dccbc229f0b930fd094b4a821cf64c22c81eb1e90.

Coordinates are zero-based, header-inclusive, half-open raw intervals.
Source offsets count normalized words from the entire Gutenberg body;
frontmatter, headings and tale boundaries inside that body are retained.
The sole analysis corpus remains the full 1036-cell data/corpus.json.

Commands:

    uv run --no-project --with numpy==2.3.5 python -X utf8 -B experiments/wholeword_grimm/run.py
    uv run --no-project python -X utf8 -B experiments/wholeword_grimm/check.py
    uv run --no-project python -X utf8 -B verify.py
