# A fixed 83-position bounded-forward wheel requires at least 56 positions

**Conditional result: L>=56**, strengthening N22's L>=42 for the same
bounded-motion output wheel. This is a lower bound on wheel positions, not
on distinct plaintext characters and not a recovered alphabet or mechanism.
The user is correct that 37 or larger character alphabets are plausible;
this result addresses only this specific wheel geometry.

The model has one fixed 83-distinct-value cipher wheel in any unknown order.
Each output follows a forward advance of at most L, with no hidden emissions,
rewiring or additional complete turns. Initial phases may differ by panel.
The larger-wheel case was explicitly open in N22. No plaintext language,
crib, aligned input word, common reset or numeric wheel order is used.

## A six-transition certificate

Every pair of 19,43,47 appears as an adjacent transition in BOTH directions:

| Transition | One occurrence |
|---|---|
| 19 -> 43 | W3[26:28] |
| 43 -> 19 | W3[27:29] |
| 19 -> 47 | E2[41:43] |
| 47 -> 19 | E1[47:49] |
| 43 -> 47 | W3[41:43] |
| 47 -> 43 | W3[68:70] |

For a reciprocal pair, the two positive clockwise distances sum to83, and
each must be at most L. Thus each distance is also at least 83-L. Put these
three symbols in whichever cyclic order their unknown wheel uses. Its three
successive gaps sum to83, and each is at least83-L. Therefore:

    3(83-L) <= 83, hence L >= ceil(166/3) = 56.

All six directions have witnesses inside the historical first floor(2n/3)
prefixes, with raw0 unused. The corpus is already exposed; this is not a
blind prediction or independent replication. Overlapping witnesses are not
separate statistical evidence. A single three-symbol clique suffices.

## Complete inventory and limits

The full sole 1036-cell corpus gives60reciprocal unordered pairs; no cross-
panel joins are included. Maximum reciprocal degree8 occurs at60, with
neighbors2,13,21,29,34,42,53,63. Available reciprocal positions number2L-82,
giving the weaker L>=45. Maximum clique size is3, so the registered clique
bound is exactly56. This is not proof the complete graph embeds at L56.
L56and above remain UNKNOWN; no wheel ordering or plaintext was fitted.

No general Wadsworth/cipher exclusion follows. Larger/spacer-filled wheels,
extra turns, changing output orders and other motion rules are outside the
excluded scope. No new cap, source alphabet or phase variant was fitted
after evaluation. No key search or language optimizer followed.

Before actual evaluation,5038tiny physical reciprocal-wheel graphs n3..7,
all cyclic orders and L1..n-1, passed degree/clique inequalities; recursive
maximum cliques agree with exhaustive subset enumeration. Two fresh full-
nine-shape known-key walks at L42and63 pass both bounds and retain all
original lengths without coverage resampling. These are supplied-key
soundness controls, not blind recovery.

Independent check.py imports no runner. It reconstructs all actual directed
edges, checks every stored coordinate and the concrete clique/degree bounds,
proves no four-clique by common-neighbor edges, physically rotates both
control wheels through all1027transitions, and checks all hashes. Runner
tiny enumeration is not separately replayed by this checker. No statistical
null or p-value is used. Full raw0-based header-inclusive half-open coordinates.

Corpus SHA-256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Result SHA-256:
72f85843cc8cad8d456fe6e442229b8b9586a6ec1b3316337068cbac14b6855c.
Plan/code/control-key/input hashes and source witnesses are in result.json;
checker/result hashes are in check_receipt.json.
