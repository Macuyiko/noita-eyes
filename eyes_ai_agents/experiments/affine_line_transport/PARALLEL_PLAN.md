# Rank-one displacement directions

Keep N625's model and four corrected trimmed word hypotheses. In F9^2,
an affine map fixing a line has displacement f(x)-x = u*phi(x), with
one common vector u. Consequently all nonstationary trajectory lines
are parallel. The path51->26->20 is collinear, and the segment65->54
has the same direction. These facts hold whether or not the displacement
direction is parallel to the fixed line.

New test: seed the fixed line, the trajectory triple, and the other
displacement segment. Propagate collinearity and parallel directions
under the four partial affine maps and inverses. Equal directions
remain equal under the same map. Lines sharing two points coincide;
parallel lines sharing even one point coincide. Reject a forced line
of size>9. Otherwise stop at a fixed point or20000 proof records; caps
are UNKNOWN. No guessed chart, language or candidate selection.

Controls: four fresh full affine maps per plant on known F9^2 coordinates,
including a rank-one shear or nonunipotent map fixing a line; use eight
fixed seed points and two off-line trajectories. Eight fixed seeds626000..7,
35 exposed points per other map, and full stutter. Verify all derived
lines/directions against actual geometry. A deliberately intersecting
parallel-line negative must fail. One global target renaming checks
invariance only. Independent proof checker verifies every target
direction equality, image and line merge from the actual corpus.

This is a finite necessary-condition test, not key recovery. All1036
target cells and original maps previously exposed. No held-out evaluation
or plaintext/language claim. Coordinates raw zero-based, header-inclusive,
half-open. The N625 result remains unchanged regardless of this extension.
