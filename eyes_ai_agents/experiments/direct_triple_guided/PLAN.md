# N823: native guided chart-swap recovery gate

Frozen before generating or fitting fresh source data. Same DIRECT nine-card
arbitrary 84-label chart model as N821: emit selected three-card set, stable
collect those cards, forbid collector input 012; common initial identity order
by card-renaming gauge; <=41 distinct fixed input heads. Actual Eyes have only
83 observed labels; an 84th is explicitly allowed. Reversibility is required.
No language, numeric chart, contiguous input window, H2 or source key hint.

New inference: chart-permutation annealing with guided swaps. Decode each
training panel, permitting collector reads only in the relaxed objective.
For every input record save its pre-read card order and selected head mask.
Fitness, smaller is better:

E = 8 * sum(popcount(head_a XOR head_b) for training word ties)
    + 2 * (N - sum(41 largest NONcollector head frequencies))
    + N*log(N) - sum(f*log(f) for ALL head frequencies)
    + 64 * number of collector reads.

Valid means all word ties exactly agree, no collector reads, and <=41 distinct
heads. Entropy improvement alone is not recovery. Zero-frequency top-head
ties are not included; positive-frequency ties use lexicographic position
triple order. Native arithmetic uses natural logarithms and IEEE doubles.

At each proposal: 70% choose a currently violated word tie and random direction;
using that endpoint's CURRENT pre-read deck, construct the triple which would
emit at its counterpart's current input head. Swap the current CT label's chart
triple with the label assigned that desired triple. 15% choose a training cell
whose head lies outside the current top41, choose nearest top41 head by Hamming
distance (uniform among ties), and construct the same type of chart swap.
15% uniformly swap two distinct chart labels. Missing guided proposals fall
back to random swaps. A guided swap may alter earlier states; fully rescore.
Proposal choices use the current state only, never source plaintext/key.

Metropolis accept improvements or with probability exp((oldE-newE)/T).
Eight independent uniform chart starts, seeds 823100..823107 for source0,
823200..823207 for source1; actual external/encrypted 823300../823400.. if gated.
Each restart <=200000 proposals, four 50000-step temperature cycles, exponential
60 -> 0.35 over each cycle; no kicks or adaptive tuning. Eight native parallel
threads via Python ctypes (GIL released). Shared per-dataset 60-second wall
deadline, checked every512 proposals. No repeat run/longer budget on failure.
Use the first valid candidate per restart and stop that restart. Selection is
the lowest-index valid restart, never reserve performance. If none is valid,
retain best-energy diagnostic charts only and fail the gate. Best-energy
charts are not training witnesses unless validity is separately established.

Inputs: sole actual corpus data/corpus.json, all1036 cells, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates raw zero-based/header-inclusive/half-open. Policies H1 E2[40:71)
~E2[75:106), H3 E4[69:102)~W4[72:105), H5 W1[30:57)~E2[35:62),
S E1[34:50)~W1[34:50). Add ties only when both endpoints are in training.
Train floor(4*payload_length/5) cells per panel; 210 reserve cells per dataset.

Fresh sources823000/1 are generated once by N821 source(), external/encrypted
raw0 respectively: arbitrary charts,37 random heads, exactly matched target
full ciphertext prefix topology and full declared input ties. No resampling
or chart/source selection. Known source keys used only for scorer validation
and physical replay, never given to search. Before unknown fitting compare
native full heads/states/objective to independent Python for256 charts:
2 known charts and254 seeded random charts, alternating dataset. This checks
the optimizer's evaluator, not unknown-key recovery.

Falsifier/capability gate: first selected valid chart must admit one bijective
source-input -> recovered-input renaming determined ONLY on training. Freeze
chart/renaming, then predict all210 reserved ciphertext cells from supplied
source inputs and recovered training states. Both sources must pass before
any actual fit. If either fails, remaining unknown-source/actual fits UNRUN.
Known-key replay or training compatibility alone cannot pass the gate.
Same model, score, selection, budgets and evaluation split on sources/actual;
no statistical null inference. Source topology is matched, not full physical
stutter fixed-point profile. Actual data/policies were previously inspected;
no blind historic forecast, p-value or language conclusion.

Independent audit regenerates sources with independent N821 checker, scores
every saved endpoint using Python literal card replay, verifies objectives,
validity, source forecasts if any, source/key/input/code/DLL hashes and budgets.
It does not independently reproduce every rejected native proposal. Finite
heuristic nonrecovery is not an exhaustive chart/model exclusion.
