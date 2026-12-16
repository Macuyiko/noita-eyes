# RS02: the game author's other public code (all repos except `poro`), read for build style

**Scope.** I read 22 git repos in `sources/gummikana/` (every one except `poro`), each checked out at its last commit before 2020-10-01. I used only read-only `cat`, `git log`, `git log -S`, `git show` and `git grep`. Nothing was built, run or imported. I did no web lookups. The vendored code (Lua, Box2D, Swift mailer, stb, the `poro` submodules inside other repos, and `Platformer-Problems` code by its co-author Martin Jonasson) was excluded except where the author's own commits touch it.

**Labels.** **SOURCE** means what the code or rule text says, quoted or paraphrased from a cited line. **INFERENCE** means my reading of what it might suggest about how the cipher was built. Relevance is rated HIGH, MED or LOW. Every inference is an idea about the author's approach. None of it is evidence about the cipher.

**Citation form.** `repo/path:line @ commit`. Commits are the HEAD commits named below unless a different one is given.

| repo | HEAD used | date |
|---|---|---|
| MonteCarlo_NoMoreMoney | 18686cf | 2015-01-23 |
| CardCreator | 9a141cc | 2015-02-01 |
| CardBackGenerator | 02f7bf1 | 2015-06-15 |
| MemoBinTester | f0b8570 | 2015-06-06 |
| qr_test | 9143353 | 2015-09-08 |
| NoMoreMeat | 80b6b08 | 2014-02-05 |
| NoMoreMoney | 3645b3d | 2015-03-09 |
| NoMoreSpace | f54669c | 2014-03-24 |
| ColdWar_CardGame | 4b63d86 | 2014-09-29 |
| GameOf20 | d408ae7 | 2016-01-17 |
| CombinatorialsAbstractGame | f9efeee | 2015-01-18 |
| ScoreTrack | 4377e40 | 2016-01-03 |
| infinite_grid.cpp | 5d4351b | 2012-02-21 |
| Platformer-Problems | 7a66cb7 | 2017-03-13 |
| NordicPresentation | c099aa0 | 2015-05-20 |
| slideshow_app | 3f32977 | 2014-09-30 |

---

## 1. Findings table

### 1a. Deck modelling

#### D1 — **The deck is a `std::vector`; the top card is `back()`**
- **Where:** CardCreator/Source/deckviewer_app.cpp:258-277 (NextCard), 279-298 (PrevCard) @9a141cc
- **SOURCE:** `NextCard` takes `mDeckFaceDown.back()`, `pop_back()`s it and `push_back`s it onto the face-up pile. `PrevCard` does the exact inverse. So a draw is a move from the end of one vector to the end of another, and every move can be undone.
- **INFERENCE · relevance:** His natural deck is an array with a moving "top" index at the end, and moves come in invertible pairs. This fits a deck kept as an array of slots, with the state changed by moving cards between positions. Whether the cipher's deck is indexed from the front or the back is untestable from this. · MED

#### D2 — **Build the deck by expanding a (count, name) list, then `std::random_shuffle` it twice**
- **Where:** CardCreator/Source/deckviewer_app.cpp:146-177 @9a141cc; added in 3152437 (2014-12-03)
- **SOURCE:** The CSV rows `count,filename` are each expanded `count` times. Then `std::random_shuffle(...)` is called **twice** in a row. No explicit seed is set. `random_shuffle` uses the CRT `rand()`, which poro's static initialiser seeds from `time(NULL)` (random.cpp:33-48, below). A "Shuffle the deck" TODO stays at line 18.
- **INFERENCE · relevance:** He uses the library shuffle and repeats it superstitiously. He does not write his own Fisher-Yates here. If the cipher's key deck was made by a shuffle, it was more likely a library or engine call than a hand-written keyed permutation. That says nothing about the *update* step. · LOW-MED

#### D3 — **Draw a uniformly random card by swapping it with the last card and popping**
- **Where:** MonteCarlo_NoMoreMoney/Source/main.cpp:62-70 @18686cf
- **SOURCE:** `r = Random(0, size-1); result = deck[r]; deck[r] = deck[size-1]; pop_back();`
- **INFERENCE · relevance:** This is his own hand-written deck primitive: **remove at index r by moving the last card into the hole**. That is a partial permutation touching exactly 2 slots, and it does not keep order. If he hand-wrote a deck update for the cipher, "swap with last" (or "with first") is in his vocabulary. It keeps nothing like cyclic order. · MED

#### D4 — **A fresh deck each simulated game; nothing carried over**
- **Where:** MonteCarlo_NoMoreMoney/Source/main.cpp:72 (deck passed **by value**), 220-229 @18686cf
- **SOURCE:** `HowManyRoundsDoesItTake(std::vector<int> deck_of_cards, ...)` gets a copy of the composed deck for every one of the 10^6 games, so each game starts from the same unshuffled composition.
- **INFERENCE · relevance:** This mirrors the lab's proven "fresh key-defined state per message". It is a natural default for him, but generic. · LOW

#### D5 — **Deck composition as a parameter: k "hit" cards plus fillers**
- **Where:** MonteCarlo_NoMoreMoney/Source/main.cpp:220-224 @18686cf; history 3232291 (4/7, then 5/6)
- **SOURCE:** `round_nums` ones (crash cards) plus `6 + (5 - round_nums)` zeros, so the deck is always 11 cards.
- **INFERENCE · relevance:** He tunes rare events by **cards-in-deck ratios**, not by probabilities. In the cipher, "rare plaintext-triggered events" could likewise be a fixed count of trigger symbols. Speculative. · LOW

#### D6 — **"Cut a pile to each player"**
- **Where:** NoMoreSpace/rules.md:38 @f54669c
- **SOURCE:** "Take the Space tiles and shuffle them and cut a pile to each player."
- **INFERENCE · relevance:** Cutting appears only as a dealing convenience. No repo models a cut as a cyclic rotation in code, except MemoBinTester's mod-52 windows (E1). · LOW

#### D7 — **Reshuffle the discard pile when the deck runs out**
- **Where:** NoMoreMeat/rules.md:177 @80b6b08
- **SOURCE:** "If the deck runs out of cards, shuffle the discard pile to make a new deck."
- **INFERENCE · relevance:** Standard. No sign of a deterministic "re-deck" rule. · LOW

#### D8 — **Fixed refill: always 3 face-up cards, replaced from the top**
- **Where:** NoMoreMoney/rules.md:117 @3645b3d
- **SOURCE:** "There should always be 3 loan cards available, so when one of them gets used draw a new one from the top of the deck."
- **INFERENCE · relevance:** A small visible window over the deck that refills from the top as cards are used. A deck-plus-window structure is an idea, not an indication. · LOW

#### D9 — **Pans: four fixed deal-out orders applied when a pile fills**
- **Where:** NoMoreMeat/rules.md:94-114, 50, 83 @80b6b08; first written in eeba07d (2014-01-23)
- **SOURCE:** A pan is "served" when it holds *players + 1* cards. The served pile is redistributed by one of four named orders: **Shuffle** (random), **Select** (players choose), **Mystery** (kept in placement order, dealt clockwise, placed face down), and **Backwards** (kept in order, dealt *counter-clockwise*). The player who placed the last card gets the first and the last card.
- **INFERENCE · relevance:** This is the closest thing in his corpus to "**a small fixed permutation of a sub-pile, chosen by a named rule and fired when a count is reached**". In shape it resembles the lab's leading member: a fixed step most of the time, plus a partial permutation E at rare events. Here the event is "pile reached N", not plaintext-keyed. The orders are reversal, identity-order deal and random, which are simple, nameable moves. If he designed E by hand, expect E to be a nameable move ("reverse a block", "deal in order", "deal backwards") rather than a random-looking permutation. · **HIGH (as an idea)**

#### D10 — **Card counts kept as data files beside the rules**
- **Where:** NoMoreMeat/card_counts.txt; ColdWar_CardGame/cards/card_count.txt; NoMoreMoney/card_counts.txt; CardCreator CSV `count,filename`
- **SOURCE:** The deck is described by data (`count,filename`), and code expands it. The NoMoreMeat food deck is **39 cards** (7 Meat, 7 Dairy, 7 Fish, 7 Eggs, 6 Broccoli, 5 Tofu; rules.md:16; card_counts.txt:3-8). The lifestyle counts disagree between card_counts.txt (15) and rules.md (30), so the files drift.
- **INFERENCE · relevance:** He builds decks data-first. The 39 matches the cipher's row width, but this is almost certainly **coincidence**: it is a composition total, not a design constant. Recorded only so nobody rediscovers it and over-reads it. · LOW


### 1b. PRNG use and seeding

#### P1 — **Default engine PRNG = Park–Miller "minimal standard" LCG (a = 16807, m = 2^31−1) on a `double` state**
- **Where:** MonteCarlo_NoMoreMoney/Source/random/random.cpp:72-84, 94-105 @18686cf (a copy of poro's `ceng` random; header dated 14.03.2006)
- **SOURCE:** `Global_LGMRandom::Next()` does Schrage's method (127773 / 2836) and returns `seed * 4.656612875e-10`. `Random(low, high)` defaults to this (random.cpp:127-137; the FAST and C-rand variants are compiled out by `#define`). `assert(seed)`: a seed of 0 is illegal.
- **INFERENCE · relevance:** If the cipher's key deck was made by an engine shuffle with a fixed seed, **this generator (or the MSVC LCG of P2) is the prime candidate.** Its integer mapping is `low + (int)((high-low+1) * Next())`. Testable only if the lab ever has a candidate "seed → deck → cipher" pipeline. The other agent covering `poro` should confirm the 2019-era version. · **HIGH (conditional)**

#### P2 — **Second generator: the MSVC `rand()` LCG (214013, 2531011), with a precedence quirk in its seeding**
- **Where:** random.cpp:109-120; random.h:181-219 (`CFastRandom`) @18686cf
- **SOURCE:** `set_fastrand_seed(seed) { g_seed = seed ^ 13 - 1; }`. In C++, `-` binds tighter than `^`, so this is **`seed ^ 12`**, probably not what was meant. Output is `(g_seed>>16) & 0x7FFF`, and `Random` takes `% range`, which is modulo-biased.
- **INFERENCE · relevance:** His seeding has small arithmetic surprises that he never noticed. If the lab ever brute-forces seeds, use the code's literal semantics, not the apparent intent. · MED (conditional)

#### P3 — **Static auto-seeding from `time(NULL)`; explicit override for determinism**
- **Where:** random.cpp:33-59 @18686cf; CardBackGenerator/Source/main.cpp:71-75 @02f7bf1 (`appconf.SetRandomSeed = ceng::SetRandomSeeds; appconf.record_events = true;` plus a commented `playback_file`)
- **SOURCE:** All three generators are seeded from wall-clock time at static-init time. The app framework can force one seed into all of them and record or replay input events.
- **INFERENCE · relevance:** He values **reproducible runs** and has replay tooling built in. A hard-coded cipher would sit comfortably in this mindset: deterministic, replayable, with any randomness frozen into constants at authoring time. · MED

#### P4 — **Hard-coded seed `1234` in user-tunable config**
- **Where:** CardBackGenerator/Source/procedural_triangles.cpp:99, 228, 459 (config default) and 116-117, 299-300, 475-476 (`CLGMRandom randomizer; randomizer.SetSeed(config.seed)`) @02f7bf1
- **SOURCE:** Every generator mode makes a **local** seeded Park–Miller instance from a config `seed` (default 1234, slider range 0..10000).
- **INFERENCE · relevance:** His idiom for "random but repeatable" is a **local generator with a small human-picked seed**. If any seed lies behind the cipher, a small, human-chosen number is more in character than a 32-bit random one. · MED

#### P5 — **He validates randomness empirically and fixed a real bias**
- **Where:** MonteCarlo_NoMoreMoney commit f3dae51 (2014-09-15) "Fixed random.h"; ed2e1a3 adds per-face frequency tests (main.cpp:135-195)
- **SOURCE:** The old `Random()` was `low + (int)((high-low)*Next() + 0.5)`, which gives the end faces half weight. After a million-roll face-frequency check he changed it to `(high-low+1)*Next()`.
- **INFERENCE · relevance:** He checks his randomness with brute-force histograms and would have checked cipher output in the same way: frequencies, per-face counts. That fits a corpus with **near-flat IC** that was perhaps "tuned until it looked uniform". The **zero adjacent doubles** could equally be a property he *checked for* or *designed in*, but nothing here shows that. · MED

#### P6 — **Weighted random that down-weights recently seen values**
- **Where:** random.cpp:152-220 (`CreateWeightedRandom`) @18686cf
- **SOURCE:** Values present in `data` get their probability multiplied by `constant` (default 0.5), then the weights are renormalised. The comment says "increase the chances of those that are not present in the bubbleline".
- **INFERENCE · relevance:** A "don't repeat recent symbols" mechanism exists in his toolbox, as engine utility code. It is suggestive of the **zero adjacent doubles** marker, but it is a sampling tool and not a cipher. The lab's mode class already explains no-doubles without it. · LOW-MED

#### P7 — **Rare per-frame trigger by a probability threshold**
- **Where:** Platformer-Problems commit b9ced63 (2013-05-20, by gummikana) Game.hx: `if ( Math.random() < 0.01 ) applyJump( playerBody );`
- **SOURCE:** A 1% per-step random event.
- **INFERENCE · relevance:** His default "rare event" is a probabilistic gate. A cipher can't use randomness at decrypt time unless it is seeded, so in a cipher the rare-event gate must be a **deterministic** predicate (the lab's τ). This is a weak hint that he thinks in "rare event per step" terms at all. · LOW


### 1c. Rule design: event triggers

#### R1 — **A rising hazard that resets on an event ("Market Instability")**
- **Where:** NoMoreMoney/rules.md:216-223 @3645b3d; simulated in MonteCarlo_NoMoreMoney/Source/main.cpp:99-124 (`HowManyRoundsDoesItTakeInc`: `crash_n++` if no crash, else `crash_n = 1`)
- **SOURCE:** Each round, a die crashes if its roll ≤ the instability. If nothing crashed, instability += 1. On any crash it **resets to 1**.
- **INFERENCE · relevance:** This is his signature trigger design: **state that builds up each step until an event fires, then resets**. In cipher terms, a counter or accumulator driven by the plaintext that fires the rare partial permutation E when it crosses a threshold and then resets. That would make E's firing *rare but not random*: spaced by a run-length of non-events. It is consistent with the lab's "rare plaintext-triggered events" and suggests a **testable shape**: inter-event gaps that look like the waiting time of a rising hazard rather than geometric gaps. · **HIGH (as an idea)**

#### R2 — **A fallback trigger: draw a card only if the primary check did not fire**
- **Where:** MonteCarlo_NoMoreMoney/Source/main.cpp:81-90 @18686cf
- **SOURCE:** `if( number_of_1s == before && DrawACard( deck ) == 1 )`: the deck is consulted **only on rounds where no die crashed**, and drawing consumes the deck.
- **INFERENCE · relevance:** This is two-layer triggering: a primary per-step check, then a secondary deck-based check on the misses. The cipher analogue would be "ρ every step; E only when some condition is *not* met". It's an idea for parameterising τ. · MED

#### R3 — **Reroll the top face**
- **Where:** MonteCarlo_NoMoreMoney/Source/main.cpp:15-18 @18686cf
- **SOURCE:** `while( d == max ) d = Random(1, max);`: the maximum face is excluded by rejection.
- **INFERENCE · relevance:** He removes an outcome by **rejecting and retrying**. Applied to a cipher, "if the output would equal the previous symbol, step again" yields exactly zero adjacent doubles. This is one more generic route to that marker. Only an idea: the lab's own class already accounts for no-doubles, and the depressed gaps of 2–3 are not explained by single-step rejection. · MED

#### R4 — **A pile fills at N, then a redistribution fires**
- **Where:** NoMoreMeat/rules.md:50, 83-90 @80b6b08
- **SOURCE:** "A pan is full if it has as many cards as the number of players + 1", and then it is served immediately.
- **INFERENCE · relevance:** This is **count-triggered** rather than value-triggered. With R1 it shows his triggers are usually *accumulation thresholds*, not "on letter X". It is a mild counterweight to a purely letter-keyed τ. · MED

#### R5 — **Neighbour-sum placement rule on a 5×5 grid**
- **Where:** GameOf20/rules.md:34-37 @d408ae7
- **SOURCE:** "If an empty space has 1 or zero adjacent tiles then only the lowest number tile you have can be placed there. If … 2 or more adjacent tiles then only the tile that is the sum of the adjacent tiles."
- **INFERENCE · relevance:** His abstract rules are **local, arithmetic and context-keyed**: the legal move depends on neighbouring values. That suits "R_p is a function of recent plaintext context" more than a position schedule. · MED

#### R6 — **Brute-force counting of how often a rule can fire**
- **Where:** CombinatorialsAbstractGame/run_me.py:3-79 @f9efeee; output combitorials_without_center_number.txt
- **SOURCE:** Nested loops count, for each tile value, the 2-, 3- and 4-subsets of the other tiles that sum to it. This sizes how often the GameOf20 sum rule is satisfiable.
- **INFERENCE · relevance:** **He sizes rule frequency by exhaustive enumeration before playtesting.** For a cipher he would likely have tuned E's rarity, or the length of the field-letter runs, by counting over his plaintexts. · MED

#### R7 — **Draft 1, then 2 at a time**
- **Where:** GameOf20/rules.md:21-22 @d408ae7
- **SOURCE:** The first player takes one tile, then players alternate taking 2 until one tile remains.
- **INFERENCE · relevance:** A balance trick, the "pie rule" idea. · LOW

#### R8 — **A designer's problems list: variation by discarding a few cards per deck**
- **Where:** NoMoreSpace/problems.md:8-9 @f54669c
- **SOURCE:** "Variation between games: Discard a certain number of cards from each deck."
- **INFERENCE · relevance:** Variation comes from **removing cards**, not changing rules. Weak. · LOW

#### R9 — **Wrap-around rays on the board**
- **Where:** NoMoreSpace/rules.md:128 @f54669c
- **SOURCE:** "The Magnet's rays also wrap around the edges of the board."
- **INFERENCE · relevance:** He is comfortable with torus or cyclic adjacency. Weak. · LOW


### 1d. Encoding, packing and constant data

#### E1 — **A memorised deck plus a binary "position code" found by brute force (card-magic de Bruijn-style search)**
- **Where:** MemoBinTester/source/main.cpp:30-37, 61-71, 102-183; workdir/mnemonica.txt @f0b8570
- **SOURCE:** It loads **Tamariz's Mnemonica stack** (52 lines in Finnish suit codes: `ri` = risti/clubs, `he` = hertta/hearts, `ru` = ruutu/diamonds, `pa` = pata/spades, plus a rank 1-13). It maps each card to **red/black** (`IsRed`: `ri` and `pa` are black). `GetAsNum(deck, p0, p1, p2)` packs three colour bits **LSB-first (1, 2, 4)** at positions taken **mod 52**. It then searches all `i<j<k` for triples whose 8 consecutive shifts `e=0..7` give **8 distinct 3-bit values** (0 duplicates), printing every hit. A commented outer loop (116-123, 179-180) would also try every single transposition of the stack.
- **INFERENCE · relevance:** This is the strongest "how he thinks about decks and codes" artefact. (1) He treats a deck as a **cyclic sequence indexed mod N**: a cut is a rotation, and position is recovered from local features. (2) He looks for **sliding-window codes** where every window is unique, which is a de Bruijn-like property, using brute force rather than theory. (3) He packs symbols into **small binary digits, little-endian**. (4) He was ready to **perturb a known stack by a swap** to improve a property. For the cipher, the attitude carries over: a known, named start state (a "stack") plus position arithmetic mod N, and properties tuned by exhaustive search. Mechanically, the lab has **excluded** abelian or cut-only decks, so this does *not* revive Solitaire-style cuts. · **HIGH (style), LOW (mechanism)**

#### E2 — **Helper predicates that are half-done**
- **Where:** MemoBinTester/source/main.cpp:39-59 @f0b8570
- **SOURCE:** `IsPicture` tests rank ∈ {11,12,13,1}. `IsHigherThan7` actually returns `n % 2 == 0`: the name and body disagree, a placeholder.
- **INFERENCE · relevance:** He prototypes fast and leaves stubs. A shipped cipher may likewise carry **vestigial or inconsistent** rules, such as a trigger whose name or intent differs from its effect. · MED

#### E3 — **qr_test is not data encoding: it is AR card replacement for a card trick**
- **Where:** qr_test/Source/qr_parser.cpp:1437-1856 (`DoCard`), 1860-1880 (`main`: `parse.exe source_image.jpg card_image.png output_image.jpg`); qr_test.cpp:48 `DoCard("test/t7.jpg", "cards/h12.png", ...)` @9143353
- **SOURCE:** It finds four QR-style finder markers in a photo and texture-maps a chosen card image (`h12` = hearts 12, the Queen) onto the quad as two triangles (`DrawTriangle`, 1771-1831). It retries up to 12 binarisation thresholds (`for iteration < 12`). There is **no QR payload decoding, no bit stream, no Reed–Solomon, no masks.**
- **INFERENCE · relevance:** Together with E1 (June 2015) this shows a **mid-2015 interest in card magic**: memorised stacks, then photo card substitution (July–Sep 2015). It is relevant to the author's mindset (the "secret known only to the performer", with a reveal), not to the cipher mechanism. It contains no error-correction or packing idioms. · MED (mindset)

#### E4 — **Packed 2-D coordinates by shift-and-add; power-of-two chunking**
- **Where:** infinite_grid.cpp/cgridpoint.h:39-51 (`(x << 16) + y`), 54-60 (`(int64)x << 32 + y`); cinfinitegrid.h:47-74 (`mask = 0xFFFFFFF << bits`; the high bits pick the chunk, the low bits the cell) @5d4351b
- **SOURCE:** Coordinates are packed into one integer by bit shifts. The grid is split into 2^n chunks with masks.
- **INFERENCE · relevance:** His packing reflex is **binary, shift and mask**. That is *not* base-7 or base-5. A base-7-packed constant table is therefore a **deliberate, non-default choice** (or one tied to the glyph set), not his habitual packing. · MED

#### E5 — **Row-major `y * width + x` everywhere**
- **Where:** infinite_grid.cpp/carray2d.h:146-177 @5d4351b (`myDataArray[(_y * myWidth) + _x]`); CardCreator/Source/cardcreator_app.cpp:81-91 (page slots y-outer, x-inner); ScoreTrack/Source/main_griddify.cpp:608-609 (`pos.x = i % perpage_w; pos.y = i / perpage_w`)
- **SOURCE:** Every 2-D structure is row-major: left-to-right, then top-to-bottom.
- **INFERENCE · relevance:** This is his default reading order. A 39-wide row layout read row-major is in character, so a non-row-major reading order would be a deliberate choice. · MED

#### E6 — **Constants and config as X-macro lists**
- **Where:** CardBackGenerator/Source/procedural_triangles.cpp:86-103, 211-232, 434-463 @02f7bf1 (`#define CONFIG_…(list_) list_(type, name, default, MetaData(min,max))`)
- **SOURCE:** Tunable constants are declared once in macro tables that generate a struct plus UI sliders.
- **INFERENCE · relevance:** He embeds parameters as **tables of literals in code**, so a function returning 145 packed constants fits his habit of hard-coded literal tables. · LOW-MED

#### E7 — **Data in plain delimited text**
- **Where:** slideshow_app/WorkDir/data/slides.txt (`title|path`), CardCreator CSVs, ScoreTrack `planets.txt`
- **SOURCE:** Pipe and CSV text files with tiny hand-written parsers.
- **INFERENCE · relevance:** Generic. · LOW

#### E8 — **Fuzzy compare whose comment disagrees with its constant**
- **Where:** qr_test/Source/qr_parser.cpp:547-557 @9143353
- **SOURCE:** The comment says "95% percent compare", but the code allows `diff <= n1 * 0.85`.
- **INFERENCE · relevance:** Comments drift from code (as in E2). Don't trust in-game "intent" strings to match the mechanics. · LOW


### 1e. Grids, triangles, hexes and reading orders

#### G1 — **A row-by-row triangle strip with alternate rows shifted by half a width: each cell emits an up-triangle, then a down-triangle**
- **Where:** CardBackGenerator/Source/procedural_triangles.cpp:108-206 (`TrianglesLine`) @02f7bf1 (2015-06)
- **SOURCE:** `for iy (rows) { for ix = -1..count_width { x = ix*width; if (offsetted && iy % 2 == 0) x += 0.5*width; emit apex-up triangle (x, y+h)-(x+w/2, y)-(x+w, y+h); emit apex-down triangle (x+w/2, y)-(x+w, y+h)-(x+1.5w, y) } }`. The colour comes from a position gradient plus seeded jitter, snapped to the nearest colour in a palette image (`FindClosestColor`, 64-81).
- **INFERENCE · relevance:** This is the **only triangle-tiling code in the corpus**, written by him for card backs. His triangle idiom is: **rows; within a row, alternating up and down triangles emitted in pairs; every other row offset by half a cell; read row-major.** The cipher's decode is a base-5 triangle tiling over rows of 39. If the in-game glyph layout was made by similar code, the natural reading order is **row by row, left to right, up/down alternating within the row**, with an **even/odd row parity offset**. This is worth checking against the decode the lab uses: is the trigram/triangle grouping consistent with "pairs per cell" and "half-cell shift on even rows"? That is an idea for the reading-order audit, not evidence. · **HIGH (as a reading-order prior)**

#### G2 — **Index-mod-palette colour cycling with a small random bump**
- **Where:** procedural_triangles.cpp:236-245 (`CycleColors`: `index += randomizer->Random(0,3); colors[index % colors.size()]`) @02f7bf1
- **SOURCE:** Each band picks a palette entry by `(i + offset + rand 0..3) mod palette_size`.
- **INFERENCE · relevance:** This is a "position plus small random offset, mod alphabet" idiom: a **progressive alphabet with jitter**. The lab has excluded pure progressive alphabets and mod-83 linear recurrences, so this is only a note on habit. · LOW

#### G3 — **A perimeter score track walked by turning the velocity clockwise**
- **Where:** CardCreator/Source/main_grid.cpp:233-269 @9a141cc; ScoreTrack/Source/main_grid.cpp (same routine, 2015-12, now numbered from 0 instead of 1) @4377e40
- **SOURCE:** The walk starts top-left, moving right. When a side's count runs out it turns (right → down → left → up). Squares are numbered as it walks.
- **INFERENCE · relevance:** He handles non-row-major orders (spirals, perimeters) by **step-and-turn**, not by formula. This is a second reading-order prior: a "snake" or perimeter order is in his toolkit. It also shows a quiet switch from 1-based to 0-based numbering between versions, so watch for **off-by-one** origin choices. · MED

#### G4 — **Hex tiles exist only as print layouts**
- **Where:** CardCreator/Source/cardcreator_app.cpp:319 (commented `ParseCards("data/king/hexes.csv", "output/king_hex_", (376,326), (6,10), 0)`), 569 ("hexes" screenshot size) @9a141cc
- **SOURCE:** Hex tiles are laid out as rectangles on a page grid. There is no hex-coordinate code.
- **INFERENCE · relevance:** There is no hex-grid maths in the corpus. · LOW

#### G5 — **Wrap or clamp of indices: a positive modulo helper**
- **Where:** qr_test/Source/qr_parser.cpp:429-432 (`mod(x, m)` returns a non-negative result); ScoreTrack/Source/main_griddify.cpp:48-52 (`ColorClamp` wraps negative and over-range indices)
- **SOURCE:** He writes his own non-negative modulo.
- **INFERENCE · relevance:** Generic. It shows he is aware of the negative-mod trap. · LOW


### 1f. Alphabets, text, puzzles and easter eggs

#### A1 — **Finnish two-letter suit codes plus a numeric rank as card identifiers**
- **Where:** MemoBinTester/workdir/mnemonica.txt; qr_test `cards/h12.png`
- **SOURCE:** Cards are named `<suit-prefix><rank>`, with Finnish suit names and ranks 1-13.
- **INFERENCE · relevance:** His card "alphabet" is **compositional** (category × index) and **Finnish-language**. A Finnish plaintext, or Finnish-derived letter inventory (ä, ö), stays a live prior for the unknown plaintext language. It is weak and indirect. · MED

#### A2 — **Folding accents to ASCII by a parallel-string `strtr`**
- **Where:** email_mom.php/email_mom.php:208-213 @4cb51ae
- **SOURCE:** Two aligned strings map accented Latin-1 letters to ASCII ones. The Finnish UI translations are in geoloc_translations.php.
- **INFERENCE · relevance:** His alphabet-mapping idiom is the **substitution table as two aligned strings**. A cipher alphabet given as a literal string is in character. · LOW-MED

#### A3 — **Glyph tables ASCII 32..126 (95 glyphs)**
- **Where:** CardCreator/Source/main_grid.cpp:71-97; ScoreTrack/Source/main_grid.cpp (same)
- **SOURCE:** Fonts are baked for the printable ASCII range `32 + i`, with the table indexed by the `char` value directly.
- **INFERENCE · relevance:** His default text index is **raw ASCII code with an offset of 32**. If the plaintext-to-slot mapping were ASCII-derived, slot = ch − 32 or similar would be his reflex. That is one candidate for `slot(L)`. Note that 95 ≠ 83. · LOW-MED

#### A4 — **No puzzles, ciphers, hidden messages or easter eggs found**
- **Where:** all 22 repos
- **SOURCE:** See §4.
- **INFERENCE · relevance:** None. · n/a


---

## 2. The author's build style, as these repos show it

1. **He builds by prototype and brute force.** He sizes rules by exhaustive enumeration (CombinatorialsAbstractGame), checks randomness and game length by million-run Monte Carlo (MonteCarlo_NoMoreMoney), and finds codes by nested-loop search that prints every hit (MemoBinTester). He doesn't reach for closed-form theory. A cipher built by him would likely have been **iterated until a brute-force check looked right**.
2. **His decks are data, and his moves are simple and nameable.** Decks are vectors expanded from `count,name` tables. His hand-written primitives are "pop the top (back)", "remove at r by swapping in the last card", and "deal in order, deal backwards, deal shuffled, players select" (the NoMoreMeat pans). There are no riffle, faro or keyed-permutation routines anywhere in these repos.
3. **His triggers come from accumulation.** His signature rule is a counter that rises every step and resets when an event fires (Market Instability), plus count thresholds (a pan is full at players + 1). Fallbacks fire only when the primary check misses. Rare events are tuned by ratios of cards in a deck.
4. **Determinism matters to him.** Seeded local generators with small human seeds (1234), framework-wide seed override, event record and replay. The default PRNG is Park–Miller (16807, 2^31−1); the alternative is the MSVC LCG with a `seed ^ 12` seeding quirk.
5. **His packing reflex is binary.** Shift and mask, LSB-first bit weights (1, 2, 4), row-major `y*w + x`, mod-N wrap with a hand-written positive `mod`. Base-7 and base-5 never appear in his code, so their use in the game is a deliberate departure.
6. **Triangles mean rows of alternating up and down triangles with a half-cell offset on alternate rows**, emitted in pairs per cell and read row-major (CardBackGenerator, 2015).
7. **In 2015 he worked on card magic**: the Mnemonica memorised stack, colour-bit position codes, and AR card substitution. He thinks of a deck as a **known secret order** that the performer can index into, and he is willing to tweak a famous stack by a swap to gain a property.
8. **He is a fast prototyper who leaves loose ends.** Stub predicates whose names disagree with their bodies, comments that disagree with constants, superstitious double shuffles, Finnish identifiers, 1-based and 0-based numbering switched between versions.

---

## 3. What this does NOT support (guard against over-reading)

- **Nothing here is a cipher, and nothing here was found to correlate with the eye messages.** No repo contains encryption, a keyed permutation, an autokey, base-7 or base-5 packing, or a hidden text. All "bearing" entries are priors about style.
- **The NoMoreMeat 39-card food deck** is a sum of component counts (7+7+7+7+6+5). Treat its match with the 39-wide rows as coincidence. **"83" does not occur** in any of his own files.
- **MemoBinTester's cyclic, mod-52 thinking does not revive cut or translation decks.** The lab has excluded abelian and translation decks, and E1 is about locating a position, not encrypting.
- **qr_test is not an encoding experiment.** It detects finder patterns and maps textures. There is no QR payload, mask or error-correction code.
- **The PRNG findings (P1, P2) matter only if** the cipher's start deck was generated by an engine shuffle from a seed. The lab has not shown that, and a hand-composed start deck is equally in character (E1: a "named stack").
- **R1, the rising-hazard trigger, is a game-design habit.** Whether τ in the cipher behaves like it is an open, testable question. These repos give no reason to prefer it over a letter-keyed τ beyond habit.
- **The G1 triangle order** comes from decorative card-back code. It shows how he *draws* triangle rows, not how the game's glyphs are laid out or read.
- **The repos stop in 2017 at the latest** (most date from 2014–2016). His habits may have changed by the time the game was made, and the `poro` engine (covered by another agent) is the closer analogue.
- **Vendored code** (Lua, Box2D, the Swift mailer, stb, jpge, and Platformer-Problems code by its co-author) was not attributed to him.

---

## 4. Searched and found nothing

Unless noted, each search covered all 22 repos with vendored paths excluded (the `poro` submodules, `lib`, `swift`, `external`, `stb`, Lua). For history I used `git log -i -S<term>`; for the current trees, `git grep -I`.

- `cipher`, `crypt` (history) — **result:** Hits only in vendored or build files (ScoreTrack: stb in the "build trash" commit 63355dc; CardBackGenerator, NordicPresentation and slideshow_app: initial bulk commits containing poro or third-party code). **There is no cipher or crypto code by the author.**
- `encode`, `decode` (history and grep) — **result:** Only the e-mail attachment `Encoders.encode_base64` (auto_tumblr.py:105, netposti.py:80), PHP `html_entity_decode` and `utf8_decode` (email_mom.php), and vendored image codecs. **No custom encoding.**
- `permut` — **result:** No hits.
- `shuffle` — **result:** Rules text ("shuffle the deck"), CardCreator `std::random_shuffle` ×2 (D2), and the NoMoreMeat "Shuffle" pan. **There is no hand-written shuffle algorithm in any repo.**
- `deck` — **result:** Covered in D1–D10 and E1. No deck-as-cipher or keyed deck.
- `seed` — **result:** Covered in P1–P4. ColdWar and NoMoreSpace hits are in binary image commits (PNG bytes).
- `secret` — **result:** auto_tumblr.py:56 placeholder (`your_secret_tumblr_email_address`). Nothing else.
- `base` (base-N packing) — **result:** No base-5, base-7 or radix-packing code. Bit-shift packing only (E4). poro's `base64` utility is out of scope.
- `random` in Purho's non-vendored code — **result:** Covered (P1–P7, G2, CardBackGenerator restyle key `SDLK_r` at procedural_triangles.cpp:668-692, CardCreator pile_creator random file and rotation at pilecreator_app.cpp:121-125).
- Literal numbers `83`, `39`, `7919`, `1337`, `31337`, `42`, `0xDEADBEEF` in his own source and text — **result:** `39` only as the NoMoreMeat card total (D10) and as a co-author's Haxe jump-velocity constant (Platformer-Problems Settings.hx:61, not his). `1234` appears as a seed (P4). **No `83`. No primes used as constants.**
- `magic`, `trick`, `puzzle`, `riddle`, `easter`, `memoriz`, `tamariz`, `stack` — **result:** Only "ImageMagick", a "magic number?" comment in post_fx.cpp, and "odds are stacked" in a blog post. The memorised-deck work (E1) is identifiable only from the content of `mnemonica.txt`. **No puzzles, ARG hooks or hidden messages.**
- Error correction (Reed–Solomon, Hamming, checksums, Galois) — **result:** None in his own code. qr_test has none (E3).
- Hex-coordinate or triangle-coordinate maths beyond G1 — **result:** None.
- The small repos (auto_tumblr.py, netposti.py, email_mom.php, devlogger, gummiblog, license_add) — **result:** Utilities for e-mail, cron, a blog, and license headers. Only A2 (the accent-folding table) is noted. There are no cipher-relevant idioms.
- slideshow_app, NordicPresentation — **result:** A slide viewer from a pipe-delimited list, and a button-masher reaction timer with a high score. There are no relevant idioms beyond P3 (seed and replay config) and the shared misc_utils.

---

## 5. Ideas the lab could test (each would change a next step only if it came out positive)

1. **R1 shape test.** If the lab can locate candidate E events (rare large moves) in any generator fit, check whether the gaps between them look like the waiting times of a **rising hazard that resets** (an "instability" counter) rather than geometric gaps (a fixed per-letter probability). A clear rising-hazard signature would re-parameterise τ.
2. **G1 reading-order audit.** Confirm that the base-5 triangle decode over rows of 39 is invariant to, or consistent with, the "up/down pairs per cell, half-cell shift on even rows" emission order. A mismatch would flag a possible mis-ordering in the decode.
3. **D9 move shapes for E.** When fitting E (20–41 cards moved), prefer nameable block moves: reversing a block, dealing a block round-robin to k piles, or moving a block to the top or bottom. Prefer these to arbitrary partial permutations. If a nameable family fits as well as the free family, it shrinks the key space sharply.
4. **P1/P2 seed hypothesis**, only if a start-deck-from-seed hypothesis is ever on the table: use Park–Miller (16807, 2^31−1; `low + (int)((high-low+1)*Next())`) and the MSVC LCG with the literal `seed ^ 12`. The `poro` agent should confirm the 2019-era versions and the shuffle routine that would call them.
