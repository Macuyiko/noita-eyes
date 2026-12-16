# N822: key-free short-return head domains

Before target evaluation. The construction-only automaton has been inspected:
return gaps 1..5 admit 1,3,26,77,83 marked-position sets respectively.
No target domains or policy intersections have yet been evaluated.

Model: DIRECT nine-card stable collection, arbitrary bijection from 84 possible
ciphertext labels to three-card sets. Each input selects a fixed three-position
subset other than collector 012, emits its card-set label, then stable-collects
the selected cards. No language, numeric chart, or alphabet cap is imposed.
Common initial deck is assumed only for literal ciphertext-prefix input ties.
Individual updates are reversible given the input. This is not the moving-blank
rule N718/N768 and not the 83-card Naugam rule.

Question: do consecutive-occurrence return gaps contradict the trimmed
H1/H3/H5/S input-equality policy from N821, without recovering a chart? Track
the positions of the three cards represented by a returning label. Immediately
after its previous output these are 012. At each intervening step forbid reading
012 (a ciphertext double) and forbid selecting the marked set (an earlier
return). Stable partition gives the next marked state. At the final return the
input must equal the marked set. Enumerate all 84 marked states and 83 inputs;
compute exact reachable sets until the first fixed point. These domains are
necessary, not sufficient for any actual multi-label history or fixed alphabet.

Falsifier: an empty single-cell domain or empty intersection within a class of
assumed equal inputs. A nonempty screen is compatibility with this relaxation
only, not a key witness. No adjustment of policy after target evaluation.

Inputs: full data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw zero-based/header-inclusive/half-open coordinates. Evaluate both raw0
encrypted and raw0 external. All cells, no truncation. Policies:
H1 E2[40:71)~E2[75:106), H3 E4[69:102)~W4[72:105),
H5 W1[30:57)~E2[35:62), S E1[34:50)~W1[34:50).
No H2. Also propagate deterministic equal-input consequences of identical
ciphertext prefixes under the common reset. No per-symbol equalities are
asserted merely because their ciphertext labels match.

Calibration: replay both exposed full physical N821 source files with their
known keys and input words. Check each actual input against its return domain,
each equality-class intersection, and the declared full word policy. This is
semantic calibration, not unknown-key recovery or statistical null data. Apply
the identical screen to both sources and target framings. Negative diagnostics:
an adjacent ciphertext double must fail without word assumptions; a disjoint
pair of automaton domains must fail equality if such a pair exists, otherwise
report that no such pair exists (do not invent an impossible negative control).
No fitting or hyperparameter selection.

Independent check: rebuild transitions using bit masks and bit-position moves,
versus producer tuple stable partition; exhaustive n=5,k=2 state/transition
checks and all 120 initial orders with all noncollector input words of length
four; physically replay known-key sources. Recompute full target/source screens.

Budget: <=60 seconds per producer/check, bounded finite enumeration; no solver.
Evaluation is wholly retrospective, with no key fitting, forecasts, p-values,
independent replication claims or language inference. Record domains, class
counts and scope. If the domains all share a common head, explicitly identify
the resulting inability of this relaxation to refute input equalities.
