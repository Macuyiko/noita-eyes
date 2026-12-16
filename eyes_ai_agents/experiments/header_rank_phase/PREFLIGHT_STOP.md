# Runtime prerequisite failed; all source/actual decision fits unrun

The original preflight and its plain-call variant both printed logical-test
artifacts but their tool invocations returned exit1. These are not clean
execution passes. Original programs/artifacts and intermediate attempted
resolution are preserved. No source calibration, actual or matched-control
model fitting occurred. The earlier proposed plain-call resolution was not
sufficient and must not be read as a final runtime pass.

A separate standard-library supervisor obtains child returncode3221226505
(hexC0000409) after LIMITED True and END were printed. That is a process failure,
not a normal SAT completion. The numeric code is recorded without asserting a
precise C-extension fault cause. On the pinned1.9.dev17 package some tiny normal
calls exit0; a root-unit SAT proof call also fails after printing. A single
preflight-only check of newly documented1.9.dev19 reproduces root-unit/limited
SAT failures, while a nonunit UNSAT proof control exits0. The newer version was
never adopted for a model fit. This is not a performance/seed search.

Probe artifacts supervisor_probe.json,supervisor_matrix.json and
fixed_package_probe.json preserve exact results. Three earlier direct-launcher
probes failed before Python because the temporary executable path printed by
uv had disappeared. They are not native solver executions. Both stable local
venvs and the package versions remain available for reproduction. No forced
successful exit or ignored child failure was introduced.

Known-key sources/CNF assignments may still be checked in pure Python, and the
compact encoding has a mathematical equivalence proof. Such witnesses are
supplied-truth checks, not blind solver calibration. The decision gate remains
NOT_RUN, not passed or a negative cipher result. The RUP verifier supports an
independent proof path, but no actual83-symbol UNSAT proof exists here.

The active puzzle goal is not declared blocked by this backend problem. A
separate working runtime or substantively different calibrated inference is
needed before this exact search can justify a result about the ciphertext.
