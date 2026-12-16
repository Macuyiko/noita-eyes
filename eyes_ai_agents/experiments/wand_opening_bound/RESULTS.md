# The literal wand example fails before the second character

The published wand-streaming example cannot directly generate the nine actual
numeric messages under its stated reset/alphabet/first-cast framing. This
conclusion is independent of the unknown shuffle order and Lua RNG details.

The helper defines36 characters (lowercase English letters plus digits), mapped
to0..35. The example resets the same wand per message, initializes budget82,
then adds3 before its first three-action cast. Its dealt contribution K depends
on the common actions and budget85, but not on that first input value. Thus all
first outputs must be c=v+K for one common K and v in0..35.

E4[0]=27 and W1[0]=80 differ by53. No pair of values in0..35 differs by53.
Equivalently the observations require K>=45 and K<=27 simultaneously. The
intersection is empty even allowing ANY integer K, more freedom than the actual
action sequence supplies. No plaintext fitting or random-generator replay was
needed. All1036 source values were loaded; pos0 extraction is explicit.

This rules out ONLY that literal example used as direct numeric output with
ordinary first characters and common initialization. An external header,
different alphabet/budget/seed per panel, extra output relabeling, modular
reduction, or another wand-inspired construction is a DIFFERENT model and was
not tested. The source is a community demonstration, not a developer claim.
No key, plaintext, language or historical construction is established.

One additional helper file was read at the same requested commit as N239;
no foreign code/dependencies executed. Raw HTTP and source/plan/code/corpus
hashes are bound. A supplied common-offset example retains its planted offset,
an impossible range example is rejected, and common translation preserves
feasibility. The independent checker verifies the two-panel range certificate
and enumerates all relaxed offsets rather than reusing the set intersection.
These are mechanical checks, not a statistical null or p-value.

Raw coordinates zero-based/header-inclusive/half-open; all target data previously
exposed. Receipts source.json/result.json/audit.json. Reproduce:
uv.exe run --no-project python -B experiments/wand_opening_bound/run.py
and uv.exe run --no-project python -B experiments/wand_opening_bound/check.py.
The first checker launch caught an incorrectly named high-value panel (W4
instead of W1) in the checker/report. The producer's complete first-output map,
span53 and empty offset intersection were already correct. Only that panel
label was corrected before registration; no model/value/result changed. The
initial failing checker is retained as check_incorrect_panel.py.
