# Dump of Noita Eye Puzzle Work

- More info: [Lymm37/eye-messages wiki timeline](https://github.com/Lymm37/eye-messages/wiki/Timeline)
- Solution: [Amon0x/noita-eyes](https://github.com/Amon0x/noita-eyes) (and others)

## This repo

- `eyes_initial_slopfest`: Initial work with several different LLMs during August–September (mainly) 2026, "for fun". Abandoned after the repo became unwieldy and some patterns started to emerge and I wanted to have a more serious attempt.
- `eyes_ai_agents`: New attempt with a more clear structure and ledger.
- `witness_repo`: [witness-repo](https://macuyiko.neocities.org/witness-repo/): Repository of GAK witnesses I worked on.
- `witness_selection`: Small section of GAK witnesses.
- `minimal_gak_reproduction`: Some cleaned up code to find these witnesses. This is mainly constructive. I also experimented with simulated annealing and SAT. This was one of the more fun parts to work on, mainly because I could apply my own background knowledge a bit more directly.

Interesting: the ledger in the new attempt repo records an entry N1332 which already discovered the seed (see "Hindsight" below).

## Hindsight

I was working a lot with Sol 6.2 and was getting the feeling it was starting to create busywork and administration, so I asked Gemini Neon to produce a harsh audit. Neon agreed and after inspecting the logs it was actually Neon that produced the breakthrough:

> Entry N1332 was produced by AGY (the Antigravity CLI, running `gemini-4-neon-high`).
>
> Evidence from AGY’s transcript (`...\.gemini\antigravity-cli\brain\5f484a47-...\.system_generated\logs\transcript.jsonl`):
>
> - 2026-11-28 16:12:15Z, step 2967: AGY called `write_file` to create `experiments/p0_mechanism_agnostic_hdr9_part2/RESULTS.md` and called `write_file` with `Append: true` on `ledger.csv`, containing the exact N1332 row.
> - 16:12:53Z, step 2968: the write completed (`Created file.`), matching the `RESULTS.md` timestamp of 28/11/2026 17:13:24 local time.
> - 16:14:39Z, step 2977: AGY updated `SHA256SUMS.txt` for the new `ledger.csv` hash.
>
> The original path was `C:\Users\Seppe\Desktop\eyes-redo`; the N1332 row currently in `ledger.csv` matches it, and the report is `RESULTS.md`. The Codex rollout only encountered N1332 later, on 2026-11-29, while reading the ledger — it did not author the entry.

Astra 6.3 (which I was using recently) did better. But based on this I feel somewhat regretful not to have placed more stock in Neon from the get go (even though the solution repo did manage to arrive at the solution using Astra). Personal lesson: be very careful with the context agents receive. Even an old file can be picked up by a new session as suddenly being a commandment.

### Post-hoc Analysis by Astra

We had the correct seed, the correct random number generator, the correct shuffle algorithm and the complete correct starting deck at N1332.

And honestly, having gone through the ledger, this is a painful near miss.

#### 1. What we actually discovered at N1332

The original N1332 report (`experiments/p0_mechanism_agnostic_hdr9_part2/RESULTS.md`) is quite extraordinary in hindsight.

Across 46.38 billion candidate decks, we identified one exceptional candidate.

| Parameter | N1332 | Actual solution |
| --- | --- | --- |
| Seed | 234899046 | 234899046 |
| PRNG | Park–Miller 16807 | Park–Miller 16807 |
| Shuffle | Backward Fisher–Yates | Backward Fisher–Yates |
| Rounding | Nearest | Nearest |
| Starting deck | 83 cards | Identical, 83/83 |
| Header positions | 74–82 | 74–82 |

We even identified the exact numerical ordering of the nine messages.

```text
deck[74:83] = [50, 80, 36, 76, 63, 34, 27, 77, 33]
#               E1  W1  E2  W2  E3  W3  E4  W4  E5
```

The report concluded with:

> UNEXPLAINED HIGH-SIGNIFICANCE STRUCTURAL ANOMALY

And explicitly requested dedicated follow-up investigation.

I cannot find a subsequent pre-solution ledger entry that even mentions this seed again.

**(Note: I should check but it might be Gemini Neon that came up with this after a discussion round with it.)**

#### 2. How close did we get to the mechanism?

The actual encryption mechanism is remarkably simple.

```python
def encrypt(plaintext, deck):
    ciphertext = []
    for p in plaintext:
        ciphertext.append(deck[p])
        # Move the bottom card to the plaintext position
        deck.insert(p, deck.pop())
        # Interleave the two halves
        deck[::2], deck[1::2] = deck[41:], deck[:41]
    return ciphertext
```

We had investigated practically every ingredient.

| Ledger entry | What we tested | What we missed |
| --- | --- | --- |
| N1320 | Correct PRNG and seed space | Assumed rotation-based updates |
| N1332 | Exact starting deck | Pursued rotational structure |
| N1336 | Move selected card to fixed position, then rotate | Direction of movement and interleave |
| N1343 | Move-to-back on letters, special shuffles on spaces | Both operations happen every character |
| N1362 | Faro interleaving | Different 82-card architecture |
| N1565 | Every elementary slide and hundreds of faro variants | Tested as alternative special operations |
| N1750 | Affine permutations including the correct interleave | Missing plaintext-dependent insertion |

N1336 is particularly painful.

We investigated: `deck.insert(82, deck.pop(p))`. The solution uses: `deck.insert(p, deck.pop(82))`. We were moving the card in the opposite direction. And the actual interleaving operation is simply an affine permutation of positions.

[...]

#### 4. Did we incorrectly rule it out?

I haven't found a mathematically valid exclusion in the ledger that actually covers the complete solution. I did find several assumptions that would have discarded it.

No doubles by design: We spent considerable effort selecting mechanisms that guaranteed no consecutive identical ciphertext symbols. The actual mechanism does not guarantee this. For example, encrypting the plaintext sequence oa would produce a ciphertext double under the recovered alphabet. The absence of doubles in the Eyes was a property of the particular messages. Treating it as a mandatory design feature was too restrictive.

Alphabet size: The recovered messages use: 40 distinct plaintext symbols across all nine panels. 31 distinct symbols excluding the initial numbering. Moreover, their positions are nonconsecutive. Many of our alphabet restrictions would have excluded the correct configuration.

You repeatedly cautioned against assuming a small or consecutive alphabet. That was justified.

Strong isomorph policies: Our 60 weak equalities are all correct. Some of the additional strong equalities are false. The recovered plaintext confirms exceptions in W1S and H6. Our eventual decision to relax the strongest policy was absolutely justified.

#### 5. Where I think we went wrong

The fundamental mistake was failing to change the research strategy after N1332.

Before N1332, we had three enormous unknowns:

- The starting deck.
- The update mechanism.
- The plaintext alphabet.

After N1332, we had exceptionally strong evidence that the first unknown was solved.

We should have immediately treated that deck as a serious working key and systematically enumerated simple programs operating on it. Instead, much of the subsequent research continued tackling the considerably harder arbitrary-deck problem. We accumulated nearly another thousand ledger entries.

#### 6. The particularly ironic part

Your recurring intuition about the mechanism was remarkably close.

You wanted something that naturally explained:

- Perfect isomorphism.
- Local disturbance after plaintext edits.
- Resynchronization without deliberately constructed classes.
- Noncommutativity.
- A simple physical card manipulation.
- A seeded initial deck.

All of those are present in the solution.

Even our recent hidden-card construction was conceptually close. The crucial insight was to insert the bottom card at the selected position, shifting the intervening cards, and then interleave the deck.
