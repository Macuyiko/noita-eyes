# Frozen-fit capability audit

Audit the existing N603 synthetic receipt without refitting or rerunning a
solver. Reconstruct its four 21-cell rows from seed60371 and check the exact
phase, offset, wheel and tied-readout equations. Model: six cyclic phases,
one aliased readout pair, arbitrary permutation wheel on83 eyes, and16
input operations (phase increment, readout center).

Falsifier for predictive identification: two assignments satisfying every
original fitted equation emit different eyes on the same future operation
word from phase zero. Search all reachable phases by breadth-first search
over the16 operations; a maximum of6 states and96 edges is sufficient.
Swap only wheel labels absent from the fitted readout equations and unequal
to the fixed anchor66. This preserves every fitted equation exactly.

Budget: deterministic standard-library audit, no optimization, no target
fitting and no language scoring. Controls: repeat the check on the supplied
true-key assignment and on the blind assignment; independently replay all
64 fitted readouts after each swap. Recovery check: compare behavior of the
generating and returned operations under the same16 input identities.
Distinct numerical keys alone are not evidence of different behavior.

All calibration data and target data were previously exposed. Counterexample
words are selected after seeing the fits: they are identifiability witnesses,
not independent predictions. The original fixture has no evaluation split.
No claim that these16 operations are distinct plaintext letters, uniquely
decodable, globally perfectly isomorphic, or the actual Eyes cipher follows.
The actual corpus is loaded in full solely to record its identity and size.
Positions are zero-based, header-inclusive, half-open.
