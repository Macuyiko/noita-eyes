# N375 — trained fivegram score did not solve orientation-map recovery

Both known-message recovery gates failed:29/348 and54/348 reserved characters,
against the frozen314/348 threshold. Actual Eyes and matched control fits were
NOT RUN. This is not an exclusion of orientation-dependent homophony, English,
larger alphabets, or dynamic mechanisms. No recovered plaintext or key.

Two fresh naturally occurring Gutenberg prose slices were encoded with separate
83-alias homophonic maps for raw even/odd triangle orientations. Each has160/166
types observed in training; no coverage resampling was used. The evaluated
alphabet is uppercase letters and space, conditional rather than established.
Source normalization and seeds are reproducible in run.py/result.json.

New objective uses the actual N374 trained table: mean byte-valued fivegram
score times global character entropy. It is neither a normalized likelihood nor
the complete external solver objective. The8start32sweep full27-option coordinate
heat bath evaluated2,294,784 candidate maps across both plants; all tested best
candidates, including unsampled ones, were eligible for selection. Selected
training scores564.565 and573.837 fall below true-key scores688.576 and690.277.
The true keys were scored after selection and never used for refitting. This
shows an optimization shortfall on these fixtures, not rejection by the objective
of those actual true keys. There is no causal equal-work comparison with N370.

Independent checker PASS:560 retained initial/best/final/sweep maps and scores,
32 native/scalar preflight objectives,216 conditional entries, all1036 physical
triangle labels, both source/key/carrier reconstructions2072 raw cells,805
protected-control atoms, and all selection/freezes/output/recovery/gate bindings.
It checks neither every stochastic draw nor global optimality. The reused control
preserves phase-labelled split counts/bigrams and repeated raw4gram multiplicities;
training fivegrams differ. One comparator would not supply a p-value.

All1036 canonical symbols retained and unchanged; all target/source material
previously exposed. Raw zero-based/header-inclusive/half-open positions; type
2*rawvalue+rawposition%2. Train679/reserve348. Exact corpus/source/resource/code/key
hashes in result.json; result and independent checker hashes in check.json.
Terminal processes, no live job. No parameter or budget retry authorized by this
result. The next investigation should change the inference strategy or seek a
structural constraint, rather than treat another temperature/start count as a lead.
