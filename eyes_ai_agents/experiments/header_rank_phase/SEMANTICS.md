# Model and factored encoding, conditional on the hypothesis

Let q be a permutation of residues0..82, with inverse circular deck C. A panel's
first raw symbol h sets its phase to q(h). For body index t, emitted raw symbol
c=C[(p+q(h)+t) mod83], where p belongs to one shared unknown support S,|S|<=37.
This is an explicit model, not an observation or an interpretation established
for Noita. Arbitrary independent panel phases and extra updates remain outside.

The normalized rank key q(0)=0 loses no model: adding one constant to every q
value cancels in q(c)-q(h), and leaves S unchanged. For a nonzero common clock
step a, multiplying q and S by the inverse of a gives step1;83 is prime.
This coordinate change is not a decoder or identified physical deck.

Q[c,r] means q(c)=r. Row and column exactly-one constraints give a bijection.
U[s] is the Boolean support indicator; a sequential counter bounds its mass.
Define B[m,z]=U[(z-q(h_m)) mod83]. When Q[h_m,r] is true, the two clauses
(-Q,-B,U) and(-Q,B,-U) force that equality for every z. There is exactly one
active header rank, so these definitions are simultaneously consistent.

At body time t and raw label c, Q[c,r]=>B[m,(r-t)mod83]. With the definition
above, this is exactly U[(q(c)-q(h_m)-t)mod83]=true. Conversely every feasible
q,S can set all B to their definitions and satisfy every occurrence clause.
The other header-rank conditionals are inactive. Thus factoring is equivalent
to the direct occurrence-by-rank-pair encoding, not a relaxation.

The own sequential counter uses s[i,j] to imply at least j+1 true inputs among
the first i+1. Forward clauses force every actual prefix count into these bits;
overflow clauses reject a(k+1)st input. Assigning bits to their actual prefix
threshold values extends every input vector of weight<=k. Unused high-threshold
bits in early rows need not be forced false for this existential equivalence.
At k0 all inputs are false; at k>=number of inputs no constraint is needed.

For the nine-panel679-body-prefix shape, this gives24365 Boolean variables and
227273 clauses:40836 row/column clauses,6077 support-counter clauses,1 gauge,
124002 shifted-support links,56357 occurrence clauses. A direct model's
679*83*83=4677631 occurrence rank-pair clauses are replaced by the latter two
families. These counts concern the input SHAPE, not a solved actual instance.

SAT assignments can be checked by literal evaluation and physical circular
emission. Such an assignment proves compatibility only. A mathematical UNSAT
claim would require both the encoding equivalence and an independently checked
complete proof for the actual CNF. Small fixtures, known-key clause satisfaction
and a printed solver Boolean do not provide such an actual proof. Native
runtime preflight failed; no source/actual fit was launched.
