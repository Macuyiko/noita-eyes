# What the Eyes force in short-cycle landing skip

If each input permutation contains only cycles of length one,
two or three, the Eyes force one input to swap labels 17 and 36.
This follows from four observations alone and does not require
any proposed equal-input ties.

| Older label | New output | Distinct middle labels | Output coordinates |
| ---: | ---: | --- | --- |
| 17 | 36 | 5, 73 | E3[108], W3[116] |
| 36 | 17 | 13, 47 | W1[75], E3[103] |

For a nonreturn skip in this model, (a	o b	o c) must
complete as (c	o a) in a three-cycle. Two different middles
would need different codes that both map (c) to (a).
That is impossible with globally unambiguous decoding, because
codes with the same first landing collide at a state where
neither skips. Thus a repeated ordered chord requires a
direct landing. Once (a	o c) is present, its code already
emits (c) at every observed state with older label (a)
and middle distinct from (c). Every observation of that
chord has the same input.

Reciprocal direct landings must belong to one two-cycle.
If (a	o c) belonged to a three-cycle, following that cycle
twice from (c) would emit (a) at its skipping state.
The owner of direct landing (c	o a) would emit (a)
at the same state, creating a collision. Therefore all four
observations in the table share one input under the short-cycle
assumption. Books with only one- and three-cycles are excluded.
Books with two-cycles passed the test of individual forced
input components, including when all 93 proposed ties were used.
Global compatibility remains open.

Two concrete 83-label books show that cycles of lengths two and
three can provide 17 or 26 inputs, global unique decoding and
reversibility. Start with three parts of 28 and distinct shifts
(u,v,u+v) across inputs, then remove one label and splice each
interrupted three-cycle into a two-cycle. Every nonreturn emission
crosses parts. Each book replays 1,009 emissions and 93 ties.
An additional 81-label book uses three-cycles only.

The full Eyes nonreturn transition graph has **chromatic number
seven**. All fifteen edges of the clique on 20, 21, 25, 26, 30
and 54 appear in the ciphertext. The six-part case has a checked
UNSAT proof, and a seven-part assignment satisfies all 775
distinct undirected edges. The two full constructed controls
require exactly three parts. This excludes any construction
that requires nonreturn jumps to cross a fixed partition with
at most six parts, including the spliced books. It does not
exclude short-cycle books of other forms.

The initial proof checker invocation forced binary parsing on
an ASCII proof. The auditor rebuilt the exact graph CNFs and
checked the unchanged proofs in ASCII mode. Both small planted
proofs and the Eyes six-part proof verify. The independent audit
also checked both known books, all four reciprocal witness
coordinates, the clique and the full seven-part assignment.
Small preflights crossed 7,580 local mode checks and 183 valid
small two-code books. All data use the full exposed 1,036 cells
and zero-based, header-inclusive, half-open coordinates. Exact
input, codebook and formula hashes are archived. No Eyes
plaintext or key was recovered.
