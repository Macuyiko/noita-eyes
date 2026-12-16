# What one equal input can tell us after a packet-shuffle fork

The model reads a fixed lower slot according to the input, swaps its card with the top, emits the new top, and perfectly interleaves the two lower packets of 41. Each slot has one fixed choice of in-shuffle or out-shuffle. All panels start from the same deck immediately before raw position 1. Positions below are zero-based and include the header in the numbering. No input alphabet or language is fixed.

## Six-step injectivity

Number the lower slots 0 through 81. From slot x the two interleaves send a card to the two residues 2x and 2x+1 modulo 82. Which interleave gives the even destination depends on the starting half. After k steps, the reachable slots are the consecutive residues starting at 2^k x and ending at 2^k x + 2^k - 1. At any node choosing a destination bit determines the shuffle uniquely. For k at most six, all these residues are distinct. For seven steps there are 128 words and only 82 slots. The exhaustive check covered all starting slots and every word through length seven.

This applies to a moving card position even though the encoder swaps the selected card at each step. Decode in two stages. First run just the top swaps on each observed panel and record the original lower-slot token used for each read. Then transport that token through the accumulated lower-deck interleaves to obtain its actual head. The first stage tracks card replacement, the second tracks slot movement.

Suppose two panels have chosen identical interleaves up to their first possible fork. If a later pair of reads uses the same token and is hypothesized to use the same head, the intervening shuffle words send the same slot to the same destination. At distance one through six the words must be identical. The equal head then also selects the same next interleave. This implication applies to every common starting deck. The token comparison was checked for all 82 legal initial top labels; permuting the initial lower slots only renames the tokens.

## Opening consequences

- For E1/W1, one equal-input premise at any of raw 29, 30 or 31 and another at any of 37, 38 or 39 suffice. Through raw 49 the interleave choices are identical. Exactly eight input heads differ, at raw 25–28 and 33–36 inclusive.
- For E4/E5, assume equal inputs at raw 27, 31 and 38. Then the inputs at raw 39 must differ, although both ciphertext values are 54. The additional anchor at raw 42 extends the identical-shuffle conclusion through that cell. This rules out the policy that every literal agreement on the opening is an equal input under this model.
- A fitted balanced 41/41 class assignment satisfies the stated anchors for both pairs. Its independent full-body replay gives heads 8 and 20 for the two copies of 54. Other keys can use other head numbers.

A separate calculation bounds differing heads when exactly one pair of interleave choices differs. It admits an arbitrary fixed-point-free matching of the lower slots after that step. On E1/W1 raw [1,50) at least 19 input pairs then differ; with zero different interleaves the exact count is eight. Exhaustive six-slot matching oracles and physical plants check the calculation. A direct word census also verifies the two-switch fixed-slot bound for the opening islands.

The corpus was already exposed. The equal-input premises are retrospective hypotheses. The universal implications apply only to the stated read, update and reset conventions.
