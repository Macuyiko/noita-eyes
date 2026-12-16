# Do the trimmed local isomorph interpretations coexist?

Model hypothesis: ordinary fixed POSITION permutation per plaintext character,
permute then emit unique top-card label. Any repeated operation word has the
same entry-inclusive trace equality pattern, independent of initial deck/key.
No common reset, language, selector cap, source, numeric encoding or fixed
reserve cycle is assumed. This is broader than N237's IV-reserve construction.
Different/state-dependent operation choices for the same plaintext character,
noninjective readouts and other observation timing are outside scope.

Freeze four maximal registered local traces from data/relations.json:
H1 E2[39:71]~E2[74:106]; H2 E4[57:90]~E5[58:91];
H4 E4[68:98]~E5[69:99]; H3 E4[68:102]~W4[71:105].
For each L-cell trace hypothesize ONLY its last L-1 output positions encode
the same operation word; its first cell is the entry card. This is a new
conditional operation-word hypothesis, never an observation/established crib.
These four cover the12stored windows under their nested same-endpoint shifts.

For all16subsets, union the hypothesized equal operation positions, find every
pair of forced-equal operation-word starts, extend their equal-class run,
and test equality patterns on the full entry-inclusive traces. One mismatch
proves that subset inconsistent under the exact model. No mismatch=>UNKNOWN,
not a deck witness or proof of full compatibility. Report all minimal failing
subsets; no changing windows/offsets/entry timing after outcome.

Before actual:4fresh physical83-card fixtures from arbitrary different decks
under a common40-operation word; split each into overlapping33/30cell traces
offset11. All overlap-subsets must pass. Synthetic negative A=0..40 except
A[34]=0, B=0..40 has both same33/30local traces valid but their union invalid;
singleton hypotheses must pass and their conjunction fail. No statistical
null/p-value, unknown-key recovery or plaintext finding. Save all supplied keys.

Source data all1036sole data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All loaded; only hypothesized operation groups/entry traces queried. Positions
zero-based/header-inclusive/half-open, selector at rawp produces that cell;
word at raw[s+1:s+L] has entry raw[s]. All data already exposed, exact
retrospective logic/no split or prediction. Budget16subsets plus4physical
fixtures/one negative; one affine global rawrename repeats exact16procedure
as invariance check, not independent negative evidence.

Independent checker rebuilds equality classes with graph components rather
than union-find, compares canonical previous-occurrence patterns rather than
producer partial maps, exhausts all subsets/forced starts/minimality, physically
replays supplied keys and binds current corpus/relation/code/plan/result hashes.
