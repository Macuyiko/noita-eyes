# Input-selected modular affine updates on all nine messages

Use a chart q from observed labels into F83. A state is S(x)=Ax+B with A nonzero. To encrypt input p emit c=S(p), then compose on the right with T_p(x)=(a p+b)x+(k p+d). All calculations are modulo 83. An input is admissible only when its multiplier a p+b is nonzero, including the final cell. The rule is reversible online since the current state recovers p from c and then determines the next state. An arbitrary read alphabet and arbitrary assignments of its members to letters are allowed. For the numeric census the chart is frozen to the previous nine-cell modulo-83 witness, with ordinary first inputs and a common reset to identity.

## Full-message result and recovery

Across all nine panels the smallest read alphabet has 82 inputs. With constant nonzero slope all 564,898 coefficient choices are reversible throughout; 6,263 need 82 codes and the rest need 83. For input-dependent slope, 6,244 of 46,886,534 choices stay reversible throughout. Every one uses all 82 nonsingular inputs. No key gives both complete H3 and H5 input equalities, even with unrestricted input alphabet. The 83 squared identically zero-slope choices cannot encrypt. Together these cases cover all 83 to the fourth coefficient tuples.

For each branch a full-length planted example uses 37 symbols. Searching both branches using only E1 and W1 and the support cap 37 uniquely recovers the planted key. Both training panels together contain every input in its alphabet. On each plant the fixed key and read set then reproduce all 834 remaining inputs without extending the alphabet. These are fresh synthetic recovery checks. All 1036 real cells and the fitted chart were previously exposed.

With an arbitrary entry state even E3 alone needs at least 52 inputs on this chart (constant-slope minimum 54, input-dependent minimum 52). To see why the single-panel exhaustive identity-reset result allows any initial state U, reindex inputs by U(p), and conjugate every T_p by U. The new slopes and shifts remain affine functions of the new input. This preserves alphabet size and every emitted code. Several panels with unrelated entry states cannot beat the single-panel lower bound. It is not an exact common-alphabet optimum for independent resets. Affine changes of the output chart are absorbed by the same coordinate freedom.

For the variable-slope scan put h=k-b, g=(1-k)b+ad, u=1/a, v=b/a and define E[-1]=u, E[0]=c[0]+v. Then E[t+1]=c[t+1]-c[t]+(1-h)E[t]-g E[t-1]. The actual input's scale is E[t]/E[t-1]. Each zero E removes a line of (u,v) for the whole panel. search.cpp uses that sieve then decrypts by the original state equations. panel.cpp constructs the affine forms separately and counts distinct ratios. The Python audit cross-checks the recurrence against direct decryption on 1000 random draws (skipping zero a), re-encrypts all reported full-corpus minimizing keys, and checks the E3 witnesses.

## A consequence independent of the fitted chart

Assume only that H3 and H5 represent equal inputs in this machine, every panel starts in the same state, and its differing first symbol is an ordinary input. A and B now denote the affine state coefficients; on receiving an output c their update is
(A',B') = (bA-aB+ac, dA+(1-k)B+kc).
The linear part L has determinant g. Two exceptions can be eliminated without any numerical chart.

* If g=0 the preimage of p under T_p, namely ((1-k)p-d)/(ap+b), is constant on admissible inputs. Call that constant z. Immediately before any passage, the previous output is therefore the entry state applied to z. Two equal-input passages must map their preceding output by the same relative action that transports their passage. For H3 this demands 26 -> 26 and 26 -> 21 simultaneously.
* If a=k=0 all moves are identical, so common-reset relative actions are commuting powers of the same map. Write H3 and H5 as M and N. The observed composition NM fixes label 77 and takes 33 to 45, with M(33)=77. If M and N commute, fixation of 77 implies fixation of 33 by NM, a contradiction.

Thus L is invertible and at least one of a,k is nonzero. Just after the different first inputs the states vary affinely and injectively with the charted first label. During a subsequent literal common ciphertext prefix, each step applies the same invertible linear transformation and offset to all those states. The current decoded input (c-B)/A is a fractional linear function of the first label whose denominator is nonzero on the observed states. Within any such column its values are either all equal or all distinct.

Two consecutive columns of all equal inputs are impossible within these prefixes. Equal inputs keep the relative action unchanged; two distinct common ciphertext labels would be fixed by that action. An affine permutation fixing two values is the identity, whereas the entry states are distinct. All nine panels share raw [1:3) with values 66,5, so at least one column must contain nine different inputs. E1, W1 and E2 share raw [1:25), so at least 12 of those 24 columns must have three different inputs. The statement concerns input codes; interpreting it as a letter mismatch additionally requires a unique input per letter. Neither the literal common prefixes nor the H3/H5 ciphertext correspondences independently establish their plaintexts.

This exact branch is unattractive if similar plaintext openings are a design objective. Input-dependent arbitrary permutations, a different update law, nonce-style headers, or a different interpretation of H3/H5 change the argument. The chart-specific support result alone cannot exclude another nonlinear chart.

Coordinates are zero-based, header-inclusive, half-open. H3 is E4[68:102) vs W4[71:105); H5 is W1[29:57) vs E2[34:62). result.json pins the corpus, frozen chart, control keys and experiment artifacts.
