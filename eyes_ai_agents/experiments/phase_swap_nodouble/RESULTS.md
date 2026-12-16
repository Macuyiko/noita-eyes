# Automatic no-double under one fixed swap

Add the requirement that a just-emitted card is unavailable
on the next read, regardless of which symbol is selected.
This is a construction hypothesis beyond the corpus observation
that successive emitted eyes differ. Use one fixed
plaintext-selected transposition or identity per symbol.

Each phase rule fails all 28 two-switched-symbol branches.
Both switched slots are live in both phases. Each switched
symbol reads both slots, so its one swap must exchange them
and would leave the emitted card live. The four single-symbol
branches survive the local endpoint enumeration for each rule.
The initial screen incorrectly treated the other slot as live
when a single symbol retains its phase. The corrected enumeration
preserves those local cases. The initial output is labeled invalid.

For the two sparse rules, the single switched symbol must swap
its two heads. A fixed symbol appearing with both next phases
must swap its head with a permanently unread partner. These
partner components cannot be touched by the switch. In all eight
sparse branches, E4 raw 4 and 88 are first appearances at the
same protected head. The equality/repeated-card path in partners.json
forces use of that hidden partner already at E4 raw 2. This makes
the second unseen card impossible by the N398 first-use invariant.

For the clock the switched symbol can locally do nothing, since
its slot goes inactive immediately. The protected-partner argument
excludes that identity update in all four covers, using E2 raw 51
and 86 and the earlier use at raw 36. The clock with a nontrivial
swap other than exchanging the two switched heads remains open.

Independent replay verified all symbolic endpoint possibilities
and twelve protected paths. All 1036 cells are exposed, raw 0
external, with zero-based header-inclusive coordinates. No
key or prediction was evaluated. Hashes are in the result files.
