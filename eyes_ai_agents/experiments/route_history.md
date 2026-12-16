# N2209. The 109 duplicate prefix decisions

All data exposed, data/corpus.json full. Zero-based header-inclusive coordinates. No blind evaluation or decryption.

## Main exclusion

Take N2208's 83-slot model with a fixed set of readable slots H. Emit a card then choose one of two fixed permutations differing by a transposition. Every actual emitted card lands outside H. All nine bodies begin at raw 1 in the same complete state. The switch may depend on the entire history and current input, including a deterministic clock or arbitrarily large internal state. No private IV, lookahead or private random choices.

From the same state, the same observed card identifies exactly the same slot. A deterministic update must therefore give the same next state. Induction equates the update bit for each identical nonempty ciphertext prefix. After a fork there is no further equality imposed, even on literal reunions. The 1027 body symbols give 918 distinct nonempty prefixes. Thus only 109 duplicate decisions are removed.

N2208 already rules out unchanged cycles and all separations except 2..9 with arbitrary per-cell decisions. For each of these eight, route_causal adds prefix equivalences between separate panel executions. route_check uses a separately coded shared prefix tree and explicit actual-landing clauses for every read, without the initial rank cuts or auxiliary slot tags. Each has 180000 conflicts per case and eight known-key controls. Controls generate inputs with shared openings and deterministic history bits. The second uses the same planted decks and readable sets with a different switch policy. Pins test encoding, not blind recovery. There are no plaintext ties, alphabet cap or assumptions about numerical label order. See JSON for input hashes, keys or generated key digests, and solver statistics. UNSAT results do not have separately checked proof logs.

## Scope checks

route_seed instead emits the header at raw 0 and lets its switch bit select the initial body state. Equal header decisions and equal body prefixes force equal updates. All eight tested separations hit 180000 conflicts, hence UNKNOWN. All eight pinned plants passed. A header contributing no state at all would still fall under the main exclusion. In particular any viable header-switch fit must use both decisions. If all nine were the same then one common deterministic body state would suffice, already excluded.

route_cross keeps all decisions independent and ties only W1[30+i] to W1[60+i] for i in 4,21,10,17,11,20,12,15. No 19 to 13 matches or other inter-panel matches. Both frames and all eight separations reached 120000 conflicts. All 16 pinned controls passed. These ties need not imply the same switch in this relaxation.

## How well can the alignments be found without the disputed pair?

route_mask erases both endpoints globally in each target and omits those offsets from every candidate template. All panel starts are scanned. Equality and inequality on all remaining visible pairs must match the donor. Use the already known common 25-cell E2 template starting at 37. Even with W1 raw 44,48,74,78 hidden, only W1 starts 32,62 and E2 starts 37,72 fit. For the 23-cell W2 donor at 12 and W3 raw 26,28 and E3 raw 27,29 hidden, six starts fit. E1 and W1 at 10 and W3 at 1 join W2 at 12, W3 at 17 and E3 at 18. With only one endpoint hidden per target, either direction recovers the W1 symbols without an extra non-donor miss, whereas the middle template makes two extra wrong calls per direction. These are retrospective masked checks of preselected passages with different lengths. They do not prove any plaintext alignment or yield independent trials.

Run uv run --no-project --with python-sat python -B experiments/NAME.py for route_mask, route_cross, route_causal, route_seed, route_check. Run route_causal before route_check.
Both encodings returned UNSAT on each of the eight target cases. The first used at most 81171 conflicts and the second at most 101780. All sixteen pinned runs passed.
