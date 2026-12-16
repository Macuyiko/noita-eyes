# Noita Eyes: GAK and XGAK models

Last updated: 2026-11-30
Author: Seppe “Macuyiko” vanden Broucke

## Introduction

The nine Eye Messages, named E1, W1, E2, W2, E3, W3, E4, W4, E5, appear in [Noita’s parallel worlds](https://noita.wiki.gg/wiki/Eye_Messages).

The commonly accepted reading pairs staggered rows of five-orientation eyes into triangular trigrams. It then reads each as a base-5 numeral, and obtains the 83 values `0..82`. This is a strong transcription hypothesis (i.e. not an engine decryption routine, but it's nonetheless accepted as the default reading by the community). The resulting full ciphertexts contain 1,036 trigrams. The first trigram may have a special marker role.

We consider **nine separately reset streams**, each with its own hypothetical plaintext sequence. This doesn't rule out other puzzle constructions such as a single text later split into panels, a layer before or after the trigrams, or non-cipher metadata. In other words: results in this document are conditional on the specified transcription and cipher convention.

## Deck and operation convention

Let $C=\{0,\ldots,82\}$ be the 83 card/ciphertext labels and $P$ a finite plaintext-symbol set of size $k$. An initial deck $D_0$ is a permutation of $C$; $D_t[i]$ is the card at position $i$ before step $t$.

Every symbol $a\in P$ selects one permutation $\pi_a$ of the **positions** `0..82`, stored as a list of old positions in new-position order: $D_{t+1}[i]=D_t[\pi_a[i]]$.

For **shuffle-then-emit ordinary GAK**, the output at step $t$ is $c_t=D_{t+1}[0]=D_t[\pi_a[0]]$.

In Python:

```python
from collections.abc import Sequence

def encrypt_xgak(
    plaintext: Sequence[int],
    initial_deck: Sequence[int],
    permutations: Sequence[Sequence[int]],
    read_positions: Sequence[int],
) -> list[int]:
    deck = list(initial_deck)
    size = len(deck)
    if sorted(deck) != list(range(size)):
        raise ValueError("initial_deck must contain each card exactly once")
    if len(permutations) != len(read_positions):
        raise ValueError("one read position is required per operation")
    if any(sorted(op) != list(range(size)) for op in permutations):
        raise ValueError("every operation must permute all deck positions")
    if any(not 0 <= pos < size for pos in read_positions):
        raise ValueError("a read position is outside the deck")
    output = []
    for symbol in plaintext:
        if not 0 <= symbol < len(permutations):
            raise ValueError("unknown plaintext symbol")
        deck = [deck[old_position] for old_position in permutations[symbol]]
        output.append(deck[read_positions[symbol]])
    return output

def encrypt_gak(
    plaintext: Sequence[int],
    initial_deck: Sequence[int],
    permutations: Sequence[Sequence[int]],
) -> list[int]:
    return encrypt_xgak(
        plaintext,
        initial_deck, 
        permutations,
        [0] * len(permutations)
    )

# A three-card illustration:
assert encrypt_gak([0, 1], [0, 1, 2], [[1, 0, 2], [2, 1, 0]]) == [1, 2]
assert encrypt_xgak([0, 1], [0, 1, 2], [[1, 0, 2], [2, 1, 0]], [2, 1]) == [2, 0]
```

XGAK adds a **fixed read position per plaintext symbol** $r_a$ and emits $D_{t+1}[r_a]=D_t[\pi_a[r_a]]$. 

Hence, ordinary GAK is the special case $r_a=0$ for all $a$. This output-after formulation is equivalent to an output-first XGAK convention whose effective read position is $\pi_a[r_a]$ but it is **not** the same as emitting the current top card irrespective of the symbol and *then* shuffling (emit-then-shuffle). The latter delays the effect of the current plaintext by one output and does not immediately reveal that symbol.

**Immediate plaintext reversibility** means that, from the known current deck and the emitted card, one can uniquely recover the current symbol. In our GAK convention this requires all $\pi_a[0]$ to be distinct (i.e. different top cards in the permutation table). In XGAK it requires all effective positions $\pi_a[r_a]$ to be distinct. Merely having different complete permutations is insufficient: two symbols can still emit the same card from every deck. A reversible plaintext alphabet therefore has **at most 83 symbols** in this 83-card model.

The **tested starting-deck models** are: the fixed sorted deck `0..82`, one arbitrary deck shared by all nine messages, or nine fully independent decks. The first trigram is typically regarded as a normal step unless a test explicitly removes it. A distinct, one-use marker symbol could arrange the *post-marker* deck, but that is an additional restriction: marker symbols may otherwise recur in
the body, and a reversible marker readout must remain distinct from every body-symbol readout.

Note that since both functions above emit **exactly one card per input symbol**, their plaintext and ciphertext lengths match within this stated model. However it's still open that the puzzle could add, omit, or treat a marker separately. But again this is mainly disregarded for now.

## Ciphertext isomorphs and plaintext hypotheses

Two equal-length ciphertext windows are **isomorphic** when their *within-window equality patterns* agree. Formally, for windows $u$ and $v$ of length $\ell$, this means: $u_i=u_j\quad\Longleftrightarrow\quad v_i=v_j \qquad(0\le i,j<\ell)$.

For example, `ABAC` and `XYXZ` share the pattern `(0,1,0,2)` even though they share no literal character. Repeat **anchors** are the positions whose ciphertext value occurs at least twice *inside the chosen window*. Its repeat-covered **span** also contains positions *between* anchors, including positions whose value occurs only once.

How a window is bounded (literal copy, maximal pattern match, or frozen repeat endpoints) must be specified before using it as a plaintext hypothesis.

"Motif" in what follows below means a specified window pair, its endpoints, and its chosen anchor rule. The same repeat pattern can
be encoded by gap notation: repeated values become `A`, `B`, etc. in order of first occurrence, and each `.` is a *different* non-repeated value. In particular, even a single repeat supplies an isomorph candidate. How informative it is depends on the data and the search that found it.

**One-way GAK/XGAK fact:** if the *same plaintext word* is applied to two valid starting decks under the same operations/readouts, the two ciphertext windows are isomorphic. At the starting states there is a fixed bijection of card labels $f$ relating the decks; applying the same position permutations preserves that relation, so corresponding outputs remain related by $f$. Thus **different ciphertext equality patterns rule out an identical plaintext word** (under these model assumptions).

However, **the converse is not valid**: matching ciphertext patterns do *not* prove equal plaintext. Even the distinct plaintext words `AB` and `BA` can each give a two-distinct-card pattern with suitable GAK operations. A repeated ciphertext value *within one message* also need not mean its plaintext symbols were equal: the deck changes between those outputs.

### Allomorphs: incompatible patterns and extension limits

In the community's [allomorph terminology](https://github.com/Lymm37/eye-messages/wiki/Allomorphs), two ciphertext windows are **allomorphic** when their gap patterns differ. For a specified equal-length alignment, that is exactly the negation of isomorphism.

In symbols, there exist offsets $i<j$ such that $\bigl(u_i=u_j\bigr)\;\mathbin{\oplus}\;\bigl(v_i=v_j\bigr)$, where $\oplus$ means that exactly one side is true.

Such a pair $(i,j)$ is a **conflict certificate**: no one-to-one renaming of ciphertext cards can identify the entire windows. Different ciphertext values at one offset *alone* are not a conflict, they may simply be different renamings.

**Why allomorphs matter:** they express the **contrapositive** of the perfect-isomorphism property. For our GAK/XGAK model, $\text{same plaintext word}\Rightarrow\text{same ciphertext gap pattern}$ is proved by the deck-renaming argument above. Consequently $\text{different ciphertext gap patterns}\Rightarrow\text{different plaintext words}$ is also a theorem of that model, **not** an additional assumption about GAK/XGAK. What remains an assumption is that the Eyes use a perfectly isomorphic mechanism and that the compared windows have the proposed alignment.

An allomorph therefore says the **two aligned plaintext words cannot be identical in full**. It gives a word inequality $M^{pt}[a:a+\ell]\ne N^{pt}[b:b+\ell]$, not a symbol inequality at $i$ or $j$. This statement assumes those plaintext windows have the specified equal-length alignment, the same deterministic cipher operations, and valid deck states. In a model with possible insertions or deletions, realignment and the positions being compared must first be stated explicitly.

To bound a **proposed** shared word starting at fixed offsets $a,b$, compare its aligned prefixes. Let $L$ be their common available length and set $k_* = \min\{k\in\{2,\ldots,L\}:\exists\,0\le i<j<k\; (u_{a+i}=u_{a+j})\oplus(v_{b+i}=v_{b+j})\}$.

If $k_*$ exists, no identical plaintext word can cover **all** of these $k_*$ aligned positions: $k_*-1$ is the longest *pattern-compatible prefix* at this fixed start. Pattern-compatible is **not** plaintext-equal. If a plaintext-equal prefix of length $k_*-1$ is additionally *established*, then the symbol at offset $k_*-1$ must differ. Without that extra premise, the actual plaintext difference could have occurred earlier, even while the ciphertext stayed identical. Different proposed starts, directions of
extension, or shifted alignments have different boundaries. For an insertion/deletion hypothesis, the conflict alone proves neither the edit type nor its exact location.

**Observed example, E1/W1.** After excluding the distinct first markers, body positions 1–24 have literally identical ciphertext. At body position 25, E1 emits `80` and W1 emits `29`. That one difference is not yet a proof of different plaintext; the *allomorph certificate* uses positions 7 and 25: E1 emits `(29,80)` (unequal), while W1 emits `(29,29)` (equal). Hence an identical 25-symbol plaintext prefix is impossible under our model, even though the ciphertexts agree literally for 24 symbols. Equality of those 24 plaintext symbols remains an optional hypothesis, not a deduction.

**Earlier boundary versus later motif.** E4/W4 body positions 1–20 also match literally; positions 7 and 21 give `(60,77)` in E4 versus `(60,60)` in W4. This is an early allomorph at the same-offset alignment. The wiki's second example discusses how different repeats or a possible shifted alignment between E4, W4, and E5 can limit extensions of a later strong isomorph. It does **not** determine a deletion or establish that the separate E4 body 68–90 / W4 body 71–93 *cross-offset* plaintext-equality hypothesis is true or false. The latter 23-link premise is exactly what the H94 four-output contradiction tests. An allomorph at one alignment is not a license to assert equal plaintext at another.

**Usefulness versus logic.** Every non-isomorphic window pair technically qualifies, so a pair of unrelated stretches gives a weak allomorph. A more useful one bounds a plausible shared section, especially where a literal copy or multiple nested/overlapping repeat anchors provide context. Exact shared ciphertext and rich repeat motifs can increase *empirical confidence* that an isomorph represents repeated plaintext, but no amount of pattern matching reverses the one-way implication above. For a fixed length-$\ell$ pattern with $d$ distinct labels, an illustrative independent uniform 83-card null model assigns probability $(83)_d/83^\ell$ to that *specific* pattern. Scanning many overlapping windows and retaining only impressive hits changes the null distribution. Significance claims need a stated search procedure and suitable random controls (including message lengths, overlaps, and known literal-copy structure); they are not additional plaintext-equality axioms.

Terminology note: the linked wiki's [stutter section](https://github.com/Lymm37/eye-messages/wiki/The-Stutter-Section)
is in **E4/W4/E5**. The E1/W1/E2 shared-prefix divergence above is an example among the *first three* messages; here we call it that rather than silently using "stutter" for two different regions.

Accordingly, one should keep the following **optional constraints** separate:

1. **Cross-message anchor equality:** at corresponding repeat anchors of a frozen isomorph, the two plaintext symbols are assumed equal.
2. **Within-message repeat equality:** repeated ciphertext values inside a specified window are assumed to come from the same plaintext symbol in that message, but nothing is equated across messages.
3. **Whole-passage equality:** *every* pair of positions across the aligned passage is assumed equal, including the gaps between anchors. For the frozen E4/W4 passage this hypothesis is **UNSAT under fixed-top GAK** by full H94; that does not refute every other proposed passage.
4. **Inequality:** selected plaintext symbols are *assumed* different, while each certified allomorph *requires* only its corresponding **whole-word inequality**. Do not replace the latter by an arbitrary per-position inequality.

The first two are **different hypotheses**, not necessarily stronger/weaker versions of one another. 

(The audited `data.json` template contains 156 multi-position equality groups among 1,027 body positions (654 classes in total). It combines literal prefixes, pattern-isomorph coverage and sibling stretches by transitive closure; the separate 36 inequalities were **not** used in our UNSAT reproduction. The template also contains singletons, which impose no equality. Reading body position $p$ in a full-message sequence means Python index `p` (one-based full position $p+1$); index 0 is its marker. Nevertheless this set of used equality groups was probably too broad.)

### Which isomorph set? Enumeration is tool- and setting-dependent

"The isomorphs" are **not a canonical object**: the derived equality groups depend on which repeated windows an enumerator accepts. Two sources must not be conflated.

- The community **eye-inspector** ([tomster12/eye-inspector](https://github.com/tomster12/eye-inspector), live at [tomster12.github.io/eye-inspector](https://tomster12.github.io/eye-inspector/)) scans windows and groups them by gap pattern. Its defaults are **Max Length 50, Min Values 5** (at least five *different* repeated ciphertext values), **Shared Sections** and **Extend** checked. On the nine full ciphertexts these settings display **18 patterns / 39 instances**; the top estimated significance score is **28.13**. These are *ciphertext observations*, not automatically shared plaintext.
- The site's **Shared PT** view is a *further hypothesis*: after selecting patterns, it unions **corresponding offsets across the instances of each pattern's core, including the `.` positions**. If we select all 18 defaults, this makes **100 transitive plaintext-equality groups**. A more conservative alternative links only *corresponding repeat-anchor offsets* and makes **42 groups**. Neither equates two *different offsets* merely because they display the same ciphertext letter within one occurrence. Our earlier attempt at that latter, stronger rule produced **20 groups / 305 pairs**: those are **not the site's Shared PT groups** and must not be called the correct inspector structures.
- The **audited 156-group template** used in the UNSAT reproduction and the separate **anchor-only 100-group template** (`eye-template.json` / `all_motifs.py`) are also **different constructions**; their group counts must not be equated with the site's 100 core-column groups just because the totals coincide.

Consequently "57/100" for the 37-operation key is *its score against our older anchor template*, not an isomorph count. Against the inspector-derived **default 42 anchor-column groups**, that key satisfies **2/42**; against its **100 core-column groups**, **4/100**. These scores are witness-specific and do not prove the proposed plaintext equalities true. For the single highest-scoring pattern (four W1/E2 instances, score 28.13), there are **10** repeat-anchor columns or **18** core columns. A replay-verified **70-operation full-horizon witness** constructed by local repair now satisfies **3/10** of those anchor-column groups and all 1,036 ciphertext outputs; its remaining seven groups are open. This is a verified upper bound for a *three-group subset*, not a full pattern fit or a minimum alphabet.

Any statement that a witness "respects the isomorphic patterns" must therefore name the enumerator, its parameters, and the closure rule. Isomorphism remains one-way: a witness that fails a proposed group is not thereby *inconsistent* with the ciphertext; it simply does not exhibit that repeated-plaintext hypothesis.

**A prior UNSAT result tested a *different* hypothesis.** Setting **Max Length = 30, Min Values = 1, Shared Sections on, Extend on** displays **192 patterns / 953 instances**. Our earlier projection additionally equated **different offsets bearing the same repeated ciphertext letter within an occurrence**, yielding 14 transitive groups (largest 165). That *extra within-occurrence equality* is **UNSAT at full horizon 137** under ordinary GAK, with fixed and independent decks. It does **not** refute all 192 patterns under the site's actual Shared PT interpretation or identify any individual false-positive pattern. To see the 192 observations in the site, select **Isomorphs**, set **30** and **1**, leave both boxes checked, then click **Generate**; the site itself does not run the UNSAT check.

For the **actual default 50/5 Shared PT core-column hypothesis**, ordinary GAK is **UNSAT by full horizon 94 even with independent decks**: whole-passage equality includes the previously explained E4/W4 card-26 obstruction. The **repeat-anchor-column-only** default policy remains UNKNOWN at full horizon 137. Neither result rules out GAK without those optional plaintext-equality assumptions.

There is also a useful *ordinary-GAK-specific* screen for a proposed repeated **whole core**. If the outputs immediately before two aligned passages are the same card $c$, then identical plaintext throughout those passages must either emit $c$ in **both** passages at an aligned offset or in **neither**: a shared position permutation preserves the relation between the two decks, and the preceding common top fixes $c$ under that relation. This check refutes **three** of the default 18 pattern occurrences as whole-core plaintext equalities (including E4/W4's `(26,26)` against `(26,21)`), even though their ciphertext cores are isomorphic. Removing those three patterns leaves a 15-pattern core-column policy whose H94 and full-horizon checks returned **UNKNOWN**, not SAT. It does **not** refute their *anchor-column-only* hypotheses.

### What the conditional UNSAT actually says

`python reproduce.py` tests the *complete audited equality template* using an especially permissive ordinary-GAK model: independent starting decks, one distinct operation symbol per active template class (even if this exceeds 83), and **no** inequalities. It is UNSAT at full horizon 92 and at body-only horizon 91.

Because this model relaxes alphabet size and even plaintext reversibility, UNSAT also rules out more restricted GAK models **if all those plaintext equalities hold**. It does not reject GAK from the ciphertexts alone.

A small human-readable obstruction pinpoints the disputed premise. E4 full position 68 and W4 full position 71 both emit card **26**. If E4 body positions 68–90 and W4 body positions 71–93 contain the **same 23-symbol plaintext word**, the same 23 permutations must keep card 26 at corresponding deck positions. But E4 full position 91 emits **26**, while W4 full position 94 emits **21**. This contradicts *whole-passage equality* under fixed-top GAK, regardless of initial deck order or alphabet size. The visible isomorph alone does not assert all 23 equalities.

For the narrower frozen E4/W4 motif from repeated 79 through repeated 40, only **10 repeat-anchor pairs** are constrained. A reversible 75-operation full-horizon witness satisfies those ten links and all nine ciphertexts. The analogous E4/E5 motif individually has an 82-operation witness. Their **combination remains unresolved**; SAT for each one separately does not imply joint SAT. An all-motif test must state whether it uses cross-message matched anchors or within-message repeats and exactly which windows were frozen. Short full-horizon Z3 runs for both interpretations returned UNKNOWN.

## Verified full-horizon witnesses

The complete template-free ciphertext corpus **does** have independently replayed, immediately reversible ordinary-GAK witnesses with the fixed identity initial deck:

| Artifact | Operations actually used | Qualifying plaintext equalities |
| --- | ---: | --- |
| `witness_26.json` | **26** | 6/156 audited shared groups; not the common early prefix |
| `witness_37.json` | **37** | 53/156 shared groups, including the first 25 prefix groups |
| `witness_68.json` | **68** | Earlier top-swap-derived witness; superseded as an alphabet upper bound |

Every operation in each key is a complete 83-card permutation; every listed operation is used; the operations have distinct $\pi_a[0]$ positions. Each replays all **1,036/1,036** full ciphertext cards. 

Verify:

```text
python replay_witness.py witness_26.json
python replay_witness.py witness_37.json
python replay_witness.py witness_68.json
```

In the 37-operation key, nine operations are used exclusively for the first trigrams and the other **28** occur in the bodies. That is **28 body operations, but 37 complete-key operations**. The first nine need not be one-use markers in every model; the 26-operation key reuses its marker operations later. A verified prefix of the 37-operation key respects the weaker anchor-only template through **full horizon 35**, using 19 operations; its next output conflicts with one proposed equality at horizon 36. This is
a fact about *that witness*, not an H36 UNSAT theorem.

With the fixed common starting deck and nine different marker outputs, the immediate reversibility condition requires at least nine distinct symbols. Thus the currently demonstrated **template-free** alphabet range is **9–26**: nine is a lower bound under that start condition, and 26 is a verified upper bound, **not** a proven minimum. The 26/37 tables were supplied by the community; their authorship and original construction procedure are not established by these JSON artifacts. Their derived plaintext indices are not a demonstrated translation. Exact fitted replay proves compatibility, not that GAK was the puzzle's intended mechanism.

## What remains open

- Explain or independently reconstruct *how* the community keys were found. Their dense shuffles differ substantially from the small top-swap edits used to find the older 68-operation key.
- Freeze any claimed repeated-plaintext motifs and their boundaries **before** testing. Determine which, if any, cross-message or within-message plaintext links have independent support. Record allomorph certificates and the exact start/shift under which each bounds an extension; do not convert ciphertext isomorphism into plaintext equality by definition.
- Test bounded, immediately reversible XGAK with an explicitly frozen readout convention and positive controls. Current unhinted long-prefix searches are UNKNOWN; no xGAK explanation or exclusion has been established.
- Demand a coherent plaintext or an independently predicted consequence before calling any exact witness a decipherment.
