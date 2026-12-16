# RS02 — How the author builds things: a review of the `poro` engine (gummikana/poro)

**Requested by Ben, 2026-10-30.** This is a desk review of the game author's public C++ engine, read for his habits and idioms only. It is **not** a search for the answer and it is **not** evidence about the cipher. Everything in the "inference" column is an idea for designing hypotheses, nothing more.

**Material:** `E:\Noita Efforts\Claude lab\sources\gummikana\poro\`, HEAD `70162ac` (2019-09-17, "Update LICENSE"), 530 commits from 2010-12-15 on. Commits by year: 2010 5, 2011 241, 2012 104, 2013 86, 2014 71, 2015 22, 2019 1. **The engine is about four years older than the game's development** (almost nothing after 2015).

**Method:** read-only use of `git grep`, `git log -S/-G`, `git show` and `git blame`, plus reading the files. Nothing was built, executed or imported. No web access.

**Authorship caveat:** the repo has several committers: Petri Purho 272 commits, `gummikana` 114 (the repo owner's handle; the license header says "Copyright (c) 2003 - 2011 Petri Purho", so these are treated as his), grapefrukt 68, Dennis Belfrage 44, ahillo 23 and olli harjola 9. Each row below gives the `git blame` author. Rows not written by the author are marked **[not author]**. Several files also carry code he took from elsewhere ("ripped from", "stolen from"); those are marked **[borrowed]**.

Labels: **SOURCE** = what the code says. **INFERENCE** = my reading, with a relevance rating of HIGH, MED or LOW for hypothesis design. No row is rated HIGH: nothing in this repo is close enough to the cipher's construction to earn it.

---

## 1. Findings table

#### F1 — Home-made "checksum" in which **the input drives a moving pointer over a small state table**  ·  **MED**
- **Where:** `source/utils/checksum/cchecksum.cpp:42-79` @ `f9bb870` (Petri Purho, 2011-10-11, "Added checksum to utils")
- **SOURCE:** State `check_me[dept]` (default dept 32) is initialised as `(i+4141) ^ (i-52149)` (:53). For each input byte: `character = c*c + 1`; `check_me[pos] += character`; `skip = check_me[(pos+1) % dept] ^ character`; when skip ≤ 0, `skip = -(skip-1)`; `pos = (pos + skip) % dept` (:59-64). Output: `abs(v) % 94 + 32` for each cell, giving printable ASCII (:71-73). Defined but never called anywhere in the repo.
- **INFERENCE:** This is the only hand-made "mixing" primitive in the repo, and it is plaintext-driven state evolution: each input symbol changes the state and moves a cursor by an amount that depends on the input and on the current state. That is the same shape as the lab's working class (R_p depends on recent plaintext, not on position; PUZZLE §3.0). It shows he is comfortable inventing such a scheme ad hoc, with arbitrary keyboard-mashed constants (4141, 52149) instead of a textbook algorithm. It does **not** use permutations or swaps, and it is a hash, not an invertible cipher.

#### F2 — **Printable-ASCII band `% 94 + 32`**, used repeatedly  ·  **LOW–MED**
- **Where:** `cchecksum.cpp:72-73` (above); `source/utils/string/string.cpp:380-392` `convertNumberToString` (gummikana, pre-2011 import `5c21e6f`)
- **SOURCE:** Numbers are encoded as `char(n + 32)`, with `'~'` (126) as a unary carry: each full 94 emits a `'~'` and subtracts 94. `ConvertStringToNumbers` (:410-425) reverses this by summing `c - 32` until a non-`'~'` character.
- **INFERENCE:** His default alphabet for packing numbers into text is "ASCII 32 upward, modulus 94", with an ad hoc escape symbol for overflow instead of a positional base-N. A home-made "base-5 digits, value 25 s0 + 5 s1 + s2, cap at 82" scheme fits this taste for a small hand-rolled code with a range cap. The 83 cap itself has no counterpart here.

#### F3 — Lossy **"wrap it modulo something" character mapping**, with an off-by-one  ·  **LOW**
- **Where:** `string.cpp:517-534` `ConvertToAlphaNumeric(char)` (gummikana, pre-2011)
- **SOURCE:** `randnum = c % 61`; values below 10 become `'0'-'9'`, below 36 become `'A'-'Z'`, and the rest become `+61`, i.e. `'a'-'y'`. **The modulus is 61, not 62, so `'z'` can never be produced.** The variable is named `randnum`, though nothing in it is random.
- **INFERENCE:** When he maps between alphabets he reaches for `%` with a hand-chosen modulus and piecewise ASCII offsets, and he can leave a value unreachable without noticing. **For hypotheses:** an alphabet of "83" could be a hand-composed set of letter ranges, and gaps or bias in the mapping would be in character. (The corpus uses all 83 values, so there is no gap at the cipher's output.)

#### F4 — Three PRNGs side by side, used **interchangeably by compile-time switch**  ·  **MED**
- **Where:** `source/utils/random/random.h:120-225`, `random.cpp:73-127` (Petri Purho; reworked `b18bd50` 2012-03-21, `b4ad6b8` 2012-06-12, `8deca3d` 2012-04-29)
- **SOURCE:** (a) **Park–Miller minimal standard**, a = 16807, m = 2³¹−1, Schrage split 127773 / 2836, kept in a `double` seed, output `seed * 4.656612875e-10` (`random.cpp:73-83`; comment "Algorithm ripped from Newran02C"). This is the default `Random()`. (b) MSVC `rand`-style **LCG** `214013*s + 2531011`, returning `(s>>16) & 0x7FFF` (`random.cpp:116`; class `CFastRandom` in `random.h:187-225`). (c) `std::rand()`. `#define CENG_USE_FAST_RAND` / `CENG_USE_C_RAND` choose between them (`random.cpp:124-137`).
- **INFERENCE:** His go-to generator is Park–Miller (16807), with the MSVC LCG as the "fast" option. **If** a key schedule or deck initialisation used a PRNG, these two are the a-priori first candidates to try (a cheap, finite enumeration). He uses them as black boxes with the constants copied from a source, not designed.

#### F5 — **Integer in a range**: float scaling by default, modulo in the fast paths; history of a bias bug  ·  **LOW–MED**
- **Where:** `random.h:145,178` `low + (int)((high-low+1) * Next())`; `random.h:203,230,239` `(r % (high-low+1)) + low`; fix commit `fd625d3` (2014-09-15: "fixed a bug in integer random of LGMRandom, the scale was wrong. Used (int) + 0.5 instead of (int) + 1")
- **SOURCE:** Both range bounds are inclusive (`Random(low, high)` includes high; the doc comment `] low, high [` contradicts this). From 2011 to 2014 the default used `(int)(x*(high-low) + 0.5)`, which gives the two end values half weight. The fast paths use `% n` on a 15-bit output (modulo bias).
- **INFERENCE:** If he drew a random deck or key with his own `Random(lo, hi)`, the draw is inclusive at both ends and may be slightly biased. **For a generator-based key search:** use inclusive bounds, try both scalings (pre-2014 rounding and post-2014 floor), and try `% n`.

#### F6 — **Seed derivation**: time-based by default, an explicit integer for determinism, a bit-twiddle with an operator-precedence slip  ·  **MED**
- **Where:** `random.cpp:36-41` static `CRandomSeedSetter` (seeds every generator from `time(NULL)`); `random.cpp:53-58` `SetRandomSeeds(int)` (seeds all three from one integer and prints it); `random.cpp:112` and `random.h:193` `seed ^ 13 - 1` (`d8290a6` 2013-01-30, "changed the seed of fastrand, it's now a bit more 'random'")
- **SOURCE:** In C++, `seed ^ 13 - 1` parses as `seed ^ (13-1)`, i.e. **`seed ^ 12`**; the author very likely meant `(seed^13)-1`. In the Park–Miller path, `assert(seed)` traps a zero seed.
- **INFERENCE:** Seeds come from integers (time, a replay file, or one global int). **There is no string-to-seed or position-to-seed derivation anywhere in poro** (searched; §4). He makes seeds "more random" by casual XOR with a small constant, without checking precedence. A key derived as "integer → PRNG → deck" would be in character. A key derived as "passphrase → hash → deck" has no precedent here.

#### F7 — **Seed re-randomiser**: chaining an LCG on the seed itself  ·  **MED**
- **Where:** `source/poro/desktop/platform_desktop.cpp:453-462` @ `cf0af92` (Petri Purho, 2014-05-12)
- **SOURCE:** `GetRandomSeed()` returns the stored seed, then advances it with `seed*1103515245 + 12345` (the ANSI C / glibc LCG; "random func from nvidia-mesh-tools"). The initial seed is `1234567`, or `time(NULL)` after `Init`. The event recorder uses `time*time` (`event_recorder_impl.cpp:53`).
- **INFERENCE:** **Third LCG family** in the codebase. Each call yields the next seed, i.e. "seed a sub-system from a counter-advanced master seed". If the nine messages were each given "a fresh key-defined state" (PUZZLE §3.5) from one master, this pattern (master seed → per-message seed by repeated LCG step) is exactly how he wired per-subsystem seeds in 2014. Placeholder `1234567` shows his literal style.

#### F8 — **Value-from-seed hash** (stateless PRNG call)  ·  **LOW–MED**
- **Where:** `random.cpp` (added `136468d` 2011-10-02 "Added a method to generate a random number from input", **removed** in `b18bd50` 2012-03-21)
- **SOURCE:** `RandomizeValue(float seed, low, high)`: one Park–Miller step on `(long)(seed*1024)`, scaled into [low, high].
- **INFERENCE:** He has at least once made a **stateless "random from input"** function: a deterministic pseudo-random value keyed by an input number. A per-letter or per-position permutation derived as `PM(letter)` or `PM(position)` would be the same habit. (Position schedules are already excluded for the cipher, per BRIEF.) Short-lived, then removed.

#### F9 — **Weighted random by subtracting along a CDF**  ·  **LOW–MED**
- **Where:** `random.cpp:171-239` `CreateWeightedRandom` (Petri Purho, pre-2011), `source/utils/random/crandomvalues.h:43-58`
- **SOURCE:** Weights are normalised, then `r` is drawn and `r -= w[i]` until `w[i] >= r`. Items in `data` have their weight multiplied by a constant 0.5 ("increase the chances of those that are not present in the bubbleline"), so it **de-weights recent repeats**.
- **INFERENCE:** INFERENCE, speculative: a hand-made **anti-repeat** device. "Make what was just used less likely" is the same instinct that would produce the corpus's zero adjacent doubles and depressed gaps of 2–3, but this is a game-design tool for colour bubbles, not a cipher. Worth one line in the hypothesis list ("the author deliberately suppresses repeats"), no more.

#### F10 — **Unordered removal: swap the last element into the hole**  ·  **LOW**
- **Where:** `source/utils/vector_utils/vector_utils.h:80-112` @ `3cffa27` (Petri Purho, 2013-01-30)
- **SOURCE:** `VectorRemove`: `container[i] = container[last]; pop_back()`. `VectorRemoveAll` uses the same move, without advancing i.
- **INFERENCE:** His instinctive "deck" edit is move-last-into-gap, not shift-down or erase. If the cipher's events move a block of cards, a "take card, fill the hole with the end card" operation (a transposition with the last slot) is a natural primitive for him. This is a generic C++ idiom, so the signal is weak.

#### F11 — **No shuffle anywhere**  ·  **— (negative)**
- **Where:** whole tree, all history
- **SOURCE:** No `std::random_shuffle`, no `std::shuffle`, no hand-written Fisher–Yates, no `rotate`. `std::swap` is used only in RAII swaps and in a vertex x/y swap. `git log -S shuffle` hits only third-party stb (`16b8bac`).
- **INFERENCE:** We cannot read his Fisher–Yates direction or swap convention from this repo. **Any assumption about how he shuffles a deck is unsupported by poro.**

#### F12 — **Row-major grids with a fixed row width**, frame → (x, y) by `% per_row`, `/ per_row`  ·  **LOW**
- **Where:** `source/utils/array2d/carray2d.h:175-214` (`data[y*width + x]`); `source/game_utils/actionscript/asset_loading/Sheet.cpp:72-76` (`how_many_per_row = 4`, gummikana); `sprite.cpp:842-843` (Petri Purho); `sprite.cpp:269-270` (gummikana)
- **SOURCE:** Everything 2-D is stored row-major and read left to right, top to bottom. Sheet layouts use a hard-coded row width.
- **INFERENCE:** Consistent with the corpus's "rows of 39" being a plain row-major layout chosen by hand. Nothing here reads in column pairs or zig-zags.

#### F13 — **Quad vertex order TL, BL, TR, BR** (column zig-zag) and strip → triangle expansion `(i-2, i-1, i)`  ·  **LOW (mostly negative)**
- **Where:** `source/poro/desktop/graphics_opengl.cpp:1315-1322` **[not author: grapefrukt]**; `graphics_opengl.cpp:546-553` (gummikana); `:1020-1032`
- **SOURCE:** A two-row strip is fed column by column, top then bottom, and triangles are taken as consecutive triples.
- **INFERENCE:** A two-row strip with a b c / d e f in this order gives a,d,b,e,c,f, i.e. triangles (a,d,b), (d,b,e), (b,e,c), (e,c,f): overlapping, with the vertex order a-d-b, not a-b-d. The decode uses the **non-overlapping** pair abd / fec. **The decode's tiling is not the engine's strip order.** Recorded so nobody over-reads "he works with triangle strips".

#### F14 — **Embedded constant tables**: a fixed-stride array with sentinel padding and per-entry comments  ·  **LOW–MED**
- **Where:** `source/game_utils/drawlines/drawlines.cpp:49-50` `GLYPH_SIZE 112`, `g_simplex[95*112]`; `:752-796` `DrawHersheyText` (Petri Purho, `876e6bd` 2013-03-11) **[borrowed: "stolen from Mikko Mononen ... Used with permission"]**
- **SOURCE:** Glyph data sits inline as `char` literals: `npts, adv, x, y, ...`, padded with −1 to a fixed 112 per glyph, with `/* Ascii N */` comments. Letters are indexed as `text[i] - 32` and checked with `c > 95` (an off-by-one: 95 glyphs means the maximum index is 94).
- **INFERENCE:** The only large inline numeric table in the repo, and it is borrowed. It shows the house style he accepts for "data as a C array of small ints with fixed-size records and a padding sentinel", which is comparable to "145 packed constants in one function, with a trailing row terminator the loader strips" (PUZZLE §1). The −1 sentinel padding and fixed record stride are worth remembering when reading the 145 constants (are there pad or terminator values?).

#### F15 — **Letter indexing = ASCII − 32** (printable band 32..126, 95 glyphs)  ·  **MED**
- **Where:** `drawlines.cpp:763`; `examples/FontBuilder/source/main.cpp:77-89` (`stbtt_bakedchar g_cdata[95]; // ASCII 32..126`, `SetCharQuad(i + 32, ...)`); `string.cpp:380-425` (F2)
- **SOURCE:** Every text table in his code is keyed by raw ASCII code, or by ASCII − 32. Case is handled with `toupper`/`tolower` (`string.cpp:350-375`). There is no custom alphabet ordering anywhere.
- **INFERENCE:** His reflex for "index a letter" is its ASCII code minus 32. A plaintext alphabet built as a contiguous **ASCII range** (for example 32..114 = 83 codes, or similar subranges) is the kind of choice his code would make, more than a hand-ordered keyword alphabet. This is a hypothesis generator only: the corpus is 83 symbols, and 95 − 83 = 12 printable codes would be dropped under such a reading.

#### F16 — **Byte packing**: big-endian, MSB first, by shifts and masks  ·  **LOW**
- **Where:** `source/utils/network/network_utils.cpp:31-85` (`ConvertUint32ToHex` / `ConvertHexToUint32`; misnamed, since it emits raw bytes, not hex)
- **SOURCE:** 32-bit values are packed as 4 bytes `>>24, >>16, >>8, &0xFF`; floats are bit-cast.
- **INFERENCE:** When he packs digits into a word he writes the most significant digit first. **For the 145 base-7 constants:** most-significant-digit-first is the a-priori unpacking order. (FR 48 has already settled the storage, so this is only a consistency note.)

#### F17 — **Hand-typed, hand-tuned constants**  ·  **LOW–MED**
- **Where:** `easing.cpp:263-269` "PetriHacks" (e.g. `3.141596f` (a mistyped π), `1.043f`, `0.17f`); `cchecksum.cpp:53` (4141, 52149); `platform_desktop` seed `1234567`
- **SOURCE:** Constants are typed by hand and tuned by eye; π is mistyped.
- **INFERENCE:** His "keys" and magic numbers are likely to be human-typed values (repdigits, keyboard runs, sequences like 1234567, 4141) rather than derived. A key search over his kind of numbers is a cheap prior, not evidence.

#### F18 — **Positive-modulo wrap** for negative indices  ·  **LOW**
- **Where:** `source/utils/imagetoarray/imagetoarray.h:36-43` `ColorClamp`
- **SOURCE:** `if (i<0) i += size*((-i/size)+1); if (i>=size) i %= size;`
- **INFERENCE:** He knows and uses proper wrap-around indexing, so a cyclic deck offset `(p + k) mod 83` is idiomatic for him. Generic.


---

## 2. History search (`git log -S` / `-G`), whole history, all branches reachable from HEAD

- cipher, crypt, encrypt, decrypt, permut, random_shuffle, secret, rune — **result:** **no commits**
- encode, decode — **result:** only third-party stb_image / stb_image_write updates and license-header churn (`57106f2`, reverted back and forth 2011-01-10; `d78c465` 2011-04-11; `b99ef89` 2012-07-04; `16b8bac` 2015-01-05). No code of his own.
- shuffle — **result:** only `16b8bac` 2015-01-05 (stb update)
- glyph — **result:** `876e6bd` 2013-03-11 (Hershey font, borrowed); `8edcbeb` 2013-03-13 (FontBuilder example)
- seed — **result:** `5c21e6f` 2011-01-05 import; `136468d` 2011-10-02 **added** `RandomizeValue(seed, ...)` (F8); `b18bd50` 2012-03-21 **removed** it and **added** `SetRandomSeeds` (F6); `807f08c` 2012-03-21 event recording with recorded seed; `61ec01f` / `d5296d8` 2012-04 iPhone `GetRandomSeed`; `9bc5b08` 2013-07-11; `e373307` 2014-05-02 `CFastRandom`; `cf0af92` 2014-05-12 seed LCG (F7)
- random — **result:** 24 commits in total, all in the random/easing/platform line above; also `d8290a6` 2013-01-30 (`seed ^ 13 - 1`), `fd625d3` 2014-09-15 (range-bias fix), `8df214a` 2015-02-05 (`RandomSafe`)
- eye (`\beye`) — **result:** **no commits**
- `\b83\b`, `\b39\b` — **result:** only Hershey table comments (`/* Ascii 83 */`, `/* Ascii 39 */`) in `876e6bd` and an SDL key code (39 = `'`) in `2117fee` 2011-03-12. Not meaningful.
- `\b145\b` — **result:** **no commits**
- `% 7`, `% 5`, base-5 / base-7 / base-83 wording — **result:** **no commits**
- deleted files — **result:** none crypto-related (the deletions are easing refactors, clipper, the old sprite code, and an Xcode workaround file)

---

## 3. Author's build style (profile)

- **A pragmatic copier of primitives:** PRNGs, base64, the enum macros, the Hershey font and the Box2D math are all taken from named sources ("ripped from", "stolen from"). The constants come with them. When a standard primitive exists, he imports it and does not design his own.
- **An improviser where nothing standard is at hand:** the checksum (F1), the number-to-text code (F2) and the alphanumeric mapper (F3) are home-made, built from `%`, XOR, squaring and arbitrary constants, with no visible design rationale and no tests.
- **Tolerates small bugs and off-by-ones:** `% 61` for 62 symbols, `c > 95` for 95 glyphs, `seed ^ 13 - 1`, a mistyped π, and a range bias that lasted three years. He tunes by eye ("a bit more 'random'").
- **Integer-seed thinking:** one integer seeds everything; reproducibility comes from recording that integer (the event recorder writes `randomseed N`). Sub-seeds come from an LCG step on a master seed.
- **ASCII-native text handling:** letters are their ASCII codes, printable band 32..126, offset 32, modulus 94. There are no custom alphabets, keyword alphabets or letter-frequency logic.
- **Data as code:** fixed-stride inline arrays with sentinel padding and comment labels; row-major 2-D layouts with a hard-coded row width.
- **Comments state intent tersely** and are often jokey or profane (file `fuck_you_xcode.cpp`, the "PetriHacks" class). There are no puzzle, secret or easter-egg comments of any kind in this repo.

## 4. Searched and found nothing

- **Shuffles and permutations:** no Fisher–Yates, `random_shuffle`, `rotate`, move-to-front, deck, inverse-permutation or index-table code, in the current tree or in history.
- **String hashing or seeding from strings:** no djb2, FNV, CRC, Murmur, ×31 or ×33 hashes. No string-to-seed or position-to-seed function, apart from the short-lived float `RandomizeValue` (F8).
- **Base conversions to 5, 7 or 83:** none. No `% 5`, `% 7`, `% 83` and no base-N routine except base64 (third-party) and the 94/`~` code (F2).
- **Triangle or hex tilings and alternative reading orders:** none, apart from the GL strip handling (F13), which does not match the decode.
- **Cryptography or obfuscation:** none. The only XOR is in the checksum and the seed tweak.
- **Puzzle, secret or easter-egg markers:** no "secret", "eye", "rune" or "cipher" anywhere. The numbers 39, 83 and 145 occur only by coincidence (ASCII table comments and a key code).

## 5. What this does NOT support (guard against over-reading)

1. **Nothing here is evidence about the cipher.** The engine stops in 2015 (one license commit in 2019), well before the game's development, and the cipher's code is not in it.
2. The checksum (F1) is a **hash**, not a cipher. It is not invertible and contains no permutation. Its likeness to "plaintext-driven state update" is a likeness of style, not of algorithm. Do not plant its constants (4141, 52149, 94, 32) as cipher parameters on this basis alone.
3. The PRNGs (F4, F7) are what he used in 2011–2014. That makes them plausible first guesses, **not** the generator used for any key. The working class (BRIEF) has no PRNG in the update rule at all, so a PRNG could enter only through initial deck creation.
4. The absence of any shuffle code means we **cannot** infer his shuffle direction or convention. Do not cite poro for "he would shuffle like X".
5. ASCII − 32 indexing (F15) does not say the plaintext alphabet is an ASCII range. 83 ≠ 95, and a game cipher may well use a designed glyph set.
6. The GL triangle-strip code (F13) does **not** explain the abd / fec decode; the orders differ. Some of it is not even his (grapefrukt).
7. `Rand(x, y)` in `CArray2D` and `CSafeArray` means "random access" (an unchecked accessor), **not** randomness. Grep hits on "Rand" are mostly this.
8. Code by `gummikana` is assumed to be the author's (owner handle). Code by grapefrukt, Dennis Belfrage, ahillo and olli harjola is not his, and that is flagged where it matters.
9. "Anti-repeat" weighting (F9) is a game-feel device for colour picking. Treat it as a reminder that the author thinks about suppressing repeats, not as a mechanism for the corpus's zero doubles.

## 6. Ideas this review suggests for hypothesis design (INFERENCE only, not a plan)

- If an initial deck is PRNG-generated, the cheap first candidates are Park–Miller 16807 (double seed, Schrage), the MSVC LCG 214013/2531011 with `>>16 & 0x7FFF`, and the glibc LCG 1103515245/12345. Seeds would be small or human-typed integers, and range draws `Random(lo, hi)` are inclusive (F4–F7, F17). Ben's power rule applies: this is worth running only if a hit or a clean null would change what we do next.
- A home-made, plaintext-driven state walk (F1) is in character for him, while a textbook cipher is not. The working class "deck updated by recent plaintext" fits that temperament; this repo cannot distinguish its members.
- When reading the 145 packed constants, look for **fixed-stride records, sentinel padding and MSB-first digit order** (F14, F16).
