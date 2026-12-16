# Joint contact and cycle inference still fails its fresh recovery gate

Combining N622's transported matching equivalences with N620's chronological
cycle constraints does not recover the first fresh synthetic key within
the frozen search limits. The source sequence stops at that failure; the
other two planned plants and all actual Eyes key searches remain unrun.
The packet-turnover mechanism is not excluded.

The full model is unchanged:41 two-face cards, signed prefix turnover,
one auxiliary symbol, shared arbitrary initial deck, raw0 external and
raw1 initial back, plus the four corrected main entry-trimmed rank-word
identities. Those word identities are assumptions. The fitter sees six
complete panels only; the three held-out panels contain357 rank cells.
No language model, plaintext mapping or source key is passed to the fitter.

The new solver compresses both matching edge variables by transported
equivalence classes, removes impossible classes, imposes exact matching
constraints, adds all necessary two-vertex-cycle exclusions and uses
incremental SAT for larger connectivity cuts. A candidate is accepted
only if it reconstructs a physical deck, replays the fitted ciphertext
and satisfies the assumed repeated rank words. Selection precedes any
held-out evaluation. This is a genuine combination of the two earlier
constraint sets, not additional copies of the redundant state equations.

For fresh source623000, preliminary checks leave auxiliary42 alone.
The joint SAT problem has2201 active mate classes,2196 active contact
classes and40403 distinct no-two-cycle clauses. It examines512 matching
candidates, adds65536 connectivity cuts and returns UNKNOWN at the
candidate cap after56.61 solver-wrapper wall seconds (56.69 for the
dataset driver). It does not reach the60-second auxiliary deadline or
120-second dataset deadline. These matching candidates are not valid
physical keys or complete witnesses. No key is selected and the357
held-out ranks are never evaluated. More candidates were not attempted.

The independent standard-library audit regenerates the physical key,
rank-word equality classes, full source ciphertext and literal face
arrays. It reconstructs matching equivalence classes by graph components
rather than producer DSU, independently reaches the unit fixed point,
checks all40403 binary constraints on the known key, verifies every
candidate's matching/equivalence/binary conditions, and checks every
cut's disconnected candidate component. All65536 cuts retain the known
generating key. Thus this failure is incomplete recovery, not a source
inconsistency or evidence of a mechanism exclusion.

The three proposed source tests were prospective, but the stop-at-first-
failure rule leaves only this first test executed. The earlier N620/N622
failures remain unchanged. Nothing here admits actual key fitting or
turns the thirteen necessary-only actual survivors into valid keys.
Further searches with unchanged matching/cycle cuts are deprioritized.

The sole1036-symbol corpus is loaded for full panel shape; actual numeric
values are not fitted. Fit panels are E1/W1/E2/E4/W4/E5 and evaluation
panels W2/E3/W3. Positions are zero-based, header-inclusive and half-open
for intervals. Actual data has prior exposure; the synthetic held-out
panels are not given to the fitter. All input/code/plan hashes and matching
assignments/cuts are retained in joint.json and joint_audit.json.

Commands: joint.py with uv ortools/python-sat; joint_audit.py with standard-
library uv Python. No plaintext, language, historical key or solution.
