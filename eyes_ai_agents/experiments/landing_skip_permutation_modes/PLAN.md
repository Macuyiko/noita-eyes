# Landing skip with arbitrary input permutations

Every input selects a permutation f of the 83 labels. With distinct
previous labels a,b, emit f(a) unless f(a)=b, in which case emit f(b).
At every a,b distinct inputs have distinct outputs. The permutations
and number of inputs are free. Literal duplicate triples therefore
share input. Test this alone and then additionally impose all 93 N933
ties, using all 1,036 cells and raw zero-based, header-inclusive,
half-open coordinates. The full corpus is exposed and no prediction
split is claimed.

Enumerate every partial injective map admitted by each equality class.
For every pair of classes forbid a pair of modes if the partial maps
can neither merge as one permutation nor coexist as potentially
distinct inputs. The latter test uses pointwise inequality and the
two-step collision rule wherever defined. An empty class or UNSAT
projection falsifies this model at the specified policy. A SAT mode
certificate leaves both transitive input identification and extension
to full permutations open. Also compute a local vertex-cover lower
bound on the number of inputs from each older label and a clique
lower bound from classes that cannot use the same permutation.

Use both archived N942 full planted controls under the identical
constraints. Check their known maps against all emissions and require
the hidden-mode projection to recover a satisfying mode assignment
before examining the Eyes. Exhaustively verify the two-map collision
rule at alphabet sizes three and five and the small graph cover
routine on all simple graphs on five vertices. Use a single 30-second
SAT budget per case. Check every selected mode pair on any SAT
result and enumerate/check a small obstruction or obtain a checked
proof before calling an UNSAT verdict an exclusion. Hash all inputs
and the control keys.
