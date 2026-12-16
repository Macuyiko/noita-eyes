# Direct binary text on the fixed-rewrite tape

All eight tested cases are **UNSAT with independently verified SAT
proofs**. Neither all-printable 7-bit ASCII read from absolute moves
nor all-printable 8-bit ASCII read from turns works under the
N1112 fixed-rewrite tape model. The result applies to an arbitrary
rewrite permutation and any circumference with distinct left and
right neighbors.

The earlier N1114 total-turn bound left unrestricted printable
7-bit ASCII open. This test applies the character constraints at
their exact bit positions. Use one shared permutation U on the 83
eye values. The Boolean condition U(c[t−2])=c[t] identifies each
turn. When absolute left and right are the bits, a turn must flip
the previous bit. The sign of the first bit is independent per
panel. In the turn representation, the first move sets the
heading and each subsequent turn or straight continuation supplies
one bit. Both choices of which event represents one are allowed,
with a common convention.

Every complete character must be printable ASCII 32–126. The
encoding allows every initial alignment independently for each
panel and leaves incomplete edge characters unconstrained.
The eight cases cover both formats, both bit orders, and both
raw-0 treatments. The same 5-cell turn implication from N1113 is
added to each case. These constraints are necessary for the tape.
They do not require global consistency of site visits or specify a
starting tape. Unsatisfiability of this relaxation excludes the
corresponding physical interpretation without solving the harder
site-consistency problem.

Two fresh physical controls use the full panel shape with one
control per format. Their planted routes replay all 143 and 123
complete input characters. Both control formulas are satisfiable
with the generating key and also admit an unpinned logical
witness. These are encoding controls. The unpinned projections
are not claimed as recoveries of the physical tapes.

Independent Glucose 4 runs use a nominal budget of 100,000
conflicts per description, with eight cases in parallel. The solver
can exceed the nominal budget before returning. The four 7-bit
cases finished UNSAT after 106,754–168,069 conflicts and the
turn cases after 168–208 conflicts. All eight DRAT proofs were
accepted. The audit reconstructs every proof formula from the
full 1,036-symbol corpus, checks 1,400 cardinality groups, and
checks the character constraints against all 384 possible
7- and 8-bit words. Input indices are zero-based and header-inclusive.
Proof, formula, and control-key hashes are recorded.

This applies to one fixed rewrite shared by the panels and to the
tested direct ASCII encodings. Other bit representations, input
transformations, and other tape mechanisms remain open.
