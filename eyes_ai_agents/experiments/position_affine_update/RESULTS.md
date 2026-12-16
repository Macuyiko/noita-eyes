# Affine positional updates and homophonic capacity

Every key in this family leaves room for at most **14 plaintext
meanings** if the early cluster and both late flanks are repeated
plaintext and one static table assigns meanings to card identities.
Either late flank alone also takes the bound below 27 when added to
the early cluster. These are exact conditional bounds in both
first-symbol treatments. The separate language-agnostic score found
no reserve lift beyond the matched controls.

## Codec and guarded ranking

Read card identity at position x. The new deck at position r takes
its card from old position lambda*r+u*x+w modulo 83. Lambda is
nonzero, so the update for each rank is a permutation. Conversely,
an input card identity uniquely identifies x in the current deck.
The same initial order is used in every panel, with its arbitrary
names absorbed into the static inner chart.

If the shared raw-to-rank chart is r=a*x+b, a nonzero, its effect
is absorbed by an affine renaming of the initial identities and by
replacing w with ((lambda+u−1)*b+w)/a modulo 83. Thus the normalized
enumeration covers 82×83×83 = 564,898 update settings, including
pure cuts and an affine reorder after each read.

Fit on the first seven panels and check W4/E5. The first 30 raw
cells are used for deck updates and kept out of scoring. An eligible
bigram has both endpoints at raw positions 30 or later. Shared
prefix transitions count once. The training objective is collisions
of ordered bigrams of distinct decoded codes. The reserve objective
is the product of training and reserve frequencies summed over
these bigrams. Keys are ordered solely by the training objective,
with a lexicographic tie break.

| Case | Best training score | Frozen winner's reserve transfer |
|---|---:|---:|
| Plant, raw 0 retained lengths | 108 | 66 |
| Plant, raw 0 external lengths | 115 | 72 |
| Eyes, raw 0 retained | 62 | 15 |
| Eight N770 controls, raw 0 retained | maximum 56 | maximum 17 |
| Eyes, raw 0 external | 62 | 15 |
| Eight N770 controls, raw 0 external | maximum 55 | maximum 21 |

Both homophonic plants were encoded without adjacent raw doubles.
Both generating keys uniquely ranked first and decoded all 466
reserved latent codes. In both Eyes framings the winning key is
(42,0,65), an input-independent clock. Dropping the first raw
cell under a fixed affine update renames the codes in the suffix
by the same inverse affine map in all panels. The two equal Eyes
scores under this key are therefore one result. The reserve gate
does not advance to text fitting.

## Exact count under the alignment hypotheses

Use the 85 early ties from the four N1056 copies plus the partial
E1 copy. Separately add the 33 W4/E5 ties before W4[67], the 60
ties in the 30-cell late E4/W4/E5 triangle, and then both. This
uses the fixed offsets for each flank individually. It does not
carry a single alignment or relabeling across the junction.

For any key, connect two decoded identities whenever one of these
hypothesized equalities links them. The connected components are
the largest number of distinct meanings a static homophonic map
can assign while respecting those equalities. This generous upper
bound even counts identities absent from the corpus. It makes no
assumption about language, actual alphabet size, or which
plaintext matches hold.

| Ties imposed | Max meanings, raw 0 retained | Max meanings, raw 0 external |
|---|---:|---:|
| Early copies only, 85 | 38 | 40 |
| Early + W4/E5 left, 118 | 25 | 25 |
| Early + late triangle, 145 | 21 | 21 |
| All three groups, 178 | 14 | 14 |

The keys maximizing training capacity extend to only 6–9 and 12
components under the joint test. Of all 564,898 keys, two and
three respectively attain the joint maximum of 14. Deleting one
individual equality can split at most one component into two.
For any key in the model with a 27-meaning message, at least
**13** of the 178 proposed ties would therefore have to fail.
For 37 meanings the conditional lower bound is 23 failed ties.
This count does not identify which ties should be dropped.

Two additional physical controls have the same panel lengths and
imposed plaintext alignments. Each uses an ordinary 27-meaning
homophonic chart and a different generating key. The planted key
is the only setting retaining at least 27 components when either
late group is added to the early one. The joint maxima are 37 and
40 because the support calculation allows the chart to split
homophones wherever no tie joins them.

All Eyes data were previously examined. The alignment test was
planned separately after the original ranking. The independent
audit replays 320 shortlisted settings with literal deck arrays
and reproduces every capacity across 2,259,592 settings for the
target framings and alignment controls. Coordinates are zero-based,
header-inclusive and half-open. Inputs, code, key and result
hashes are retained.

The result constrains this normalized rank-update family with a
shared reset and static meaning table. Non-affine rank charts,
state-dependent meanings, other deck updates and different
alignment hypotheses lie outside it.
