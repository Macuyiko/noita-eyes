# Wheels driven by a single-eye parity switch

Freeze the four N588 full-policy one-eye keys and the shared
bit at raw position 1. State is an eye and that bit. Use one
unknown ordering of the 83 eyes modulo 83, or two unknown
orderings indexed by the bit. Each input adds a fixed increment
to the state coordinate. In the directional variant the source
bit negates the increment. After emitting the next eye, the
new coordinate uses the new bit. Treat equations as necessary,
without assuming unique decoding when both next bits are possible.

Fit the N577 full and entry-trimmed policies, then add the
deduplicated N578 policies. Test all four fixed triggers and all
four wheel forms, one finite elimination per distinct case.
A forced equality between different eyes on the same wheel is
an exclusion. Keep an explicit linear-combination certificate
and replay it independently. If a case survives the linear
screen, it still needs a permutation and predictive evidence.

The planted recovery gate uses fresh shuffled coordinates,
a hidden parity switch and equal input words. Validate its
known wheel equations and check the algebra on a toy forced
collision. All target inputs and alignments already exposed.
No language fit or alphabet-size cap at this stage.

As a separate relaxed model, let each input have independent
increments for source bits zero and one. Keep separate
destination wheel orderings. Compare only equal-input
transitions with the same source bit. Use the same cases,
and replay the resulting linear certificates using a fresh
sparse implementation from the raw positions. Recovery gate
uses distinct increment tables in the two phases.

For each remaining independent-step wheel, require a total
decoder from both full banks. The coordinate of the toggle
eye must coincide across banks. Otherwise one arrival
coordinate admits both possible output eyes and another
admits neither. Add that single linear equation, with a
known total plant and literal replay of every certificate.
This condition is not assumed for partial observed paths.
