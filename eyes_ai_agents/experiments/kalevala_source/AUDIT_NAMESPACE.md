# N54 original pre-target audit import failure (outcomes unchanged)

Original command:

```text
uv run --no-project --with numpy==2.5.4 --with numba==0.68.1 python -B experiments/kalevala_source/test_engine.py
```

All four full calibration scans finish with unique true offsets and original
gate=true. After saving the original preflight, its independent audit exits1:

```text
experiments/kalevala_source/check.py, preflight_check:
    prior_audit.selected_check(p, model, values)
experiments/source_linear/audit.py, selected_check:
    original = check.direct_rows(p['raw'], plaintext, 83, 26)
AttributeError: module 'check' has no attribute 'direct_rows'
```

The unchanged N53auditor uses a top-level `import check`, valid in its original
standalone command. When imported by N54, Python's existing `check` module is
instead N54's checker. This is an execution/import-namespace failure, not a failed
recovery/source-selection gate or evidence about the cipher. Original N53andN54
source files, source manifest, calibration arrays, selected keys and preflight
outcomes remain byte-preserved. No target/control fit had run.

`audit.py` is a SEPARATE post-run entry point. It imports both the independently
implemented N53checker and the N54checker by fully qualified package paths, then
sets only the imported N53auditor's `check` module reference to the exact intended
`experiments.source_linear.check` module. The original source files are not
rewritten. It logs before/after module paths and hashes and delegates all
original N54source/filter/oracle/key/gate checks unchanged.

This repairs execution resolution only. It performs verification, not new
selected fits, altered source/cipher policy, additional seeds or gate changes.
The original checker invocation remains a recorded EXIT1, never relabeled as
successful. Full independent pre-target verification must pass at the separate
entry point before target/control fitting. Residual trust remains same-agent
independent implementation, not independent human review.

## First separate entry point also failed before verification

The initial `audit.py preflight` attempt imported N54's checker by package name,
but the unchanged N53auditor then loaded a second top-level N54`check` instance.
That instance read NAMES from the partially initialized N53auditor and exited1:

```text
AttributeError: partially initialized module 'experiments.source_linear.audit'
has no attribute 'NAMES' (most likely due to a circular import)
```

This second failure and the first `audit.py` source are also preserved unchanged.
No independent preflight audit JSON was produced by either failed invocation.

`audit_resolved.py` is an explicit import bootstrap, not a revised checker. It
loads the exact independent N53checker FIRST by its fully qualified name, binds
that module to the legacy top-level `check` name BEFORE importing the unchanged
`audit.py`, and delegates the original separate entry point via runpy. A separate
namespace-resolution receipt binds the bootstrap, intended checker, unchanged
auditor and this note. It does not change equations, fit selection or gates,
re-run any selected scan, or overwrite either original failure/source.
