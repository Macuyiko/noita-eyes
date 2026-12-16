# Painless on the 93 inside-window ring equalities

Both planted 83-label rings satisfy their formulas with the rank bits pinned.
With those pins removed, both searches reached the 60-second native limit and
returned **UNKNOWN**. The predeclared recovery gate kept the Eyes CNF out of
the solver.

| Control | Wall seconds | Active workers | Conflicts | Decisions | Clause broadcast selections |
| --- | ---: | ---: | ---: | ---: | ---: |
| Planted ring 0 | 60.525 | 16 | 7,884,517 | 24,332,840 | 528,084 |
| Planted ring 1 | 60.473 | 16 | 8,684,252 | 29,899,782 | 555,886 |

The workers launched at 1.53 and 1.88 seconds. Both containers exited
normally. Broadcast selections are sharer events, and can include multiple
selections of a clause. These logs establish active search and sharing under
this configuration. They do not provide a controlled solver speed comparison
or an exclusion of any ring.

The test reused the N825 image with 16 Kissat 4.0.2 workers and local
HordeSat sharing. The encoder uses N931's deleted-rank CNF with label 0
anchored and N933's retained 30/31/32 equality split. Both positive controls
use their full exposed 1036 cells. The full Eyes corpus is loaded and its
formula constructed before the capability gate. Coordinate conventions are
zero-based, header-inclusive and half-open. Exact input, key, formula and log
hashes are recorded in result.json. The log and artifact audit passed.

Reproduce from the workspace root with Z3 5.4.1.0 and PySAT 1.9.dev23.

```powershell
uv.exe run --no-project --with z3-solver==5.4.1.0 --with python-sat==1.9.dev23 python -B experiments/suffix_ring_painless/run.py
uv.exe run --no-project --with z3-solver==5.4.1.0 --with python-sat==1.9.dev23 python -B experiments/suffix_ring_painless/check.py
```

The driver guards against overwriting the archived run. The two uniquely named
stopped containers retain the terminal state used for inspection.
