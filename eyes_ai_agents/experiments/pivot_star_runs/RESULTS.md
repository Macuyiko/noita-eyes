# N736: a valid local pivot constraint, insufficient recovery evidence

No actual key, plaintext, language or mechanism exclusion. No solver fit run.

Exact scope: N635/N735 two variable nonpivot read positions, unordered-pair
emission, then0<-low<-high<-0, five static identity-update auxiliary labels.
All1036corpus symbols retained. Removing auxiliary outputs is conditional on
this particular recipe and keeps original raw coordinates in certificates.
The four repeated-input words remain hypotheses, used only to restrict which
labels could be static auxiliaries; no ciphertext isomorph is called plaintext.

## New necessary rule

In a sequence of normal pair outputs all sharing one card, a repeated pair must
end the sequence. To continue, the shared card must be the higher-position
selected card; otherwise it enters the unread pivot. Each continuation moves
it to a lower position. Once a pair has been used, its other card enters pivot
and on the next star move is placed ABOVE the shared card. It stays above
until selected again. That repeat puts the shared card in pivot, so a further
incident pair is impossible. Static auxiliaries do not change this argument.

For example, normal ABAB forces the identity pairs A and B to be disjoint.
This is stronger than the pre-existing rule that consecutive normal pair
outputs differ, including across intervening static auxiliary outputs.
It does not identify actual card endpoints or input letters.

## Pruning assessment

Each dataset gets4096uniform chart probes, no fitting or selected best chart.
Choose an eligible auxiliary5set uniformly, then a random bijection onto78
pairs, sorting auxiliary slot names. The probes satisfy auxiliary eligibility,
but NOT the full word-map or physical-history constraints. Fractions therefore
do NOT estimate the remaining word-compatible key space or give p-values.

|Dataset|Auxiliary choices surviving normal-double rule|Normal-double rejects|Additional star rejects|Pass|Star rejects among base survivors|
|---|---:|---:|---:|---:|---:|
|actual|1287/1287|0|1032|3064|25.20%|
|source0|56/126|2277|899|920|49.42%|
|source1|1287/2002|1379|792|1925|29.15%|

All1287actual auxiliary choices survive the normal-double rule. The new rule
rejects1032/4096sampled actual charts, leaving3064. This is modest pruning
of this deliberately broad proposal distribution, with no demonstrated gain
on the harder joint recovery problem. It does not justify another unchanged
full unknown-key fit. Both complete supplied N735source keys pass.

Post-evaluation descriptive check: the raw corpus contains0ABABwindows.
Thus that particularly simple pair-disjointness instance is not directly
available in raw consecutive cells. No parameters were changed using this fact.

## Verification and boundaries

Producer enumerates all length5normal-input words at n3..6, counts
`{'3': 1, '4': 243, '5': 7776, '6': 100000}`, with no false rejection. Identity starts suffice by global card
renaming. An independent auditor imports no producer and instead intersects
pair masks over repeat intervals. It reproduces all12288chart verdicts, every
auxiliary-choice rejection and all input/key hashes. It also enumerates
157470length4words under every initial head at n3..5. Overlapping ABAB fails
all24relevant four-card initial orders; a disjoint ABAB physical history is
explicitly continued16steps. These checks support the stated induction, not
unknown key recovery. No new benchmark fixture replaces the actual corpus.

N735sources are reused, already exposed, full shape/all83/no raw adjacent
doubles/common opening/four word identities. Their full stutter profiles differ;
no difficulty/significance comparison is made. Equal4096proposal budgets only.
All positions zero-based/header-inclusive/half-open, except explicitly named
normal subsequence. No large native search or proof certificate involved.

ResultSHA256 `4826afab93fa531e9c232eb58f37d6164b3b0cc065280780b068d830e560b0c7`. AuditorSHA256 `9264f62ca2de804930b755819b41c38d160286564f1a271d7c58fb89230fffe4`.
The exact input/model/code/key/probe seed hashes are in result.json and audit.json.

Next: this rule may serve as a cheap necessary check, but another full search
needs substantially stronger identifying information or a different inference
principle. Do not reinterpret rejected random charts as rejected mechanisms,
or this modest unconditional pruning as a recovered plaintext alphabet.
