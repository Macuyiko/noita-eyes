# Seven-symbol Hutton password recovery

Frozen before search. This is a new key-recovery method, not a claim that
Hutton is established or a change to N285/N328's literal-password failures.
Use their cached documented Hutton-v2 adaptation: 83 cards, numeric initial
order; shift = password[t mod 7] + front_card + 1; password ordinals 1..83;
encryption selects clockwise and swaps input/output, decryption anticlockwise.
One shared arbitrary seven-entry password; reset each panel. No initial keyword.
Two separately evaluated frames: h0 all raw cells, h1 external raw[0] and reset.
Literal Base83 character lookup from N328. Plaintext support is exactly digits,
uppercase A-Z, underscore (space), 37 symbols. No letter fit, crib, language
score, support fitting or case folding. Other lengths/orders/supports untouched.

Question: recover a complete password and readable text, rather than test
another supplied word. Exhaustive depth-first search assigns password entries
in time order using all nine prefix traces; rejects a branch as soon as a
decoded symbol lies outside support. Once all seven entries assigned, evaluate
the rest of each training prefix. All feasible keys retained, max 1000; an
unfinished search or solution cap is UNKNOWN, never an exclusion.

Per profile budget: 500,000,000 candidate password trials, 90 seconds native
search, 1000 solutions. Wall time checked every 16384 trials; report overrun.
Both producer and independent orientation implementation get identical limits.
All profiles use raw[h:floor(2*n/3)], h0 688, h1 679 cells. Freeze all prefix
surviving keys BEFORE full decoding/348-reserve support checking. No parameter
selection using reserve. All actual data historically exposed: retrospective,
not blind prediction or a p-value. If no prefix key, no text is invented.

Calibration before actual: four fresh uniform seven-ordinal passwords (seed
332001+i), two per framing. Source final20% of pinned English prose normalized
to uppercase A-Z/digits/space, underscore space. First seven input characters
are assigned along each frame's actual ciphertext prefix trie: identical
prefixes share input; outgoing siblings get distinct source characters. This
preserves shared-opening branch structure under encryption, not all internal
isomorphs. Remaining prose from nonoverlapping fixed offsets. No key/source
resampling. Each must COMPLETE and retain true password, with its entire
plaintext reproduced. Failure stops subsequent recovery/actual fits.

Before calibration, tiny n=5, period=2 exhaustive key enumeration agrees with
separate list-based decoder for 32 cases; check positive and impossible support.
Actual and ONE existing N242 copy/bigram-preserving control get both frames
with same budget, only after all four calibration gates. No significance claim.
Independent checker uses linear card-position scans instead of inverse-position
tables, independently searches every completed profile, verifies plant source,
prefix-trie shape, encryption/decryption, survivor keys/freezes/reserve, all
input/code/key hashes. Timed-out profiles cannot be independently excluded.
Corpus is sole full1036 data/corpus.json, unchanged. Coordinates zero-based,
header-inclusive, half-open; h1 index b corresponds to raw b+1.
