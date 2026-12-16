# N825: coordinated parallel Kissat recovery using Painless

User explicitly requested trying Painless. Freeze before any CNF fitting.
Official Painless commit31e6cf957cd2bb442b41f075cf2ece789f9f1d34, archive SHA256
40fdadbde7f924275508949b75dc98ab9afac2e068ac2bd66a3d71b77a0e5e6e.
Build stock release with modern compiler in isolated Docker image, existing
base node@sha256:06e5c9f86bfa0aaa7163cf37a5eaa8805f16b9acb48e3f85645b09d459fc2a9f.
Record archive/image/binary/compiler/dependency versions, logs and exact command.
Build/setup budget300 seconds; if routine build issues require correction,
retain original failure and record changed build-only patch. No model-specific
solver changes. Source is vendored upstream; building other solver libraries
does not permit their use in the frozen Kissat-only portfolio.

Model/data unchanged from N673/N824: emit deck[i], swap i/i+33 mod83, rotate
right8; i=0..40;83 cards; common arbitrary reset. Original three trimmed word
hypotheses/untied entries. Source673000 already exposed. Original667 training
cells from panels0,1,2,6,7,8;360 reserve cells from3,4,5. Exact original headerless
CNF payload fb91ae919f40cfdedb874e084c51aae7b226c5e039ac04e21ad37892eef943f0,
12408575 clauses/3124773 Booleans. Use N824's verified DIMACS-header-only copy;
independently recheck original payload/header equivalence. No hints, key pins,
new sources, changed encoder, learned-clause import or reserve-based selection.

Single fixed portfolio:16 Kissat workers (-c=16 -solver=k), default portfolio
strategy and diversification, local learned-clause sharing strategy1,
global MPI sharing disabled (-gshr-strat=-1), native timeout600 seconds,
external660-second wall guard including startup/teardown. Container16CPU cap,
RAM64GiB cap. No seed/configuration sweep, retry after outcome or mixed-solver
portfolio. Native help/source must confirm exact argument spelling before fit;
parser-only syntax corrections are setup, not algorithm changes. Record any
default timeout/startup semantics and actual workers/sharing statistics. A
timeout or resource failure is not an exclusion. Comparing against N673 CMS
16threads is still not a controlled general solver ranking: engines/versions,
defaults/preprocessing and runtime boundaries differ.

Preflight: run the original12 tiny actual CNFs and N824 SAT/UNSAT smoke with
the same16worker/sharing configuration and10-second native budget. Independently
validate every returned SAT assignment. Four original tiny CNFs encode only
partial satisfiable masters despite physical projection rejection; do not call
them negative physical controls. The separate two-unit contradiction is the
UNSAT smoke. Confirm all16 workers instantiated on a nontrivial fixture/main
run and observe actual local clause exports/imports where available. A fast
smoke may finish before workers are all active, which is not a search claim.

Gate/falsifier: first SAT model only. Verify all12408575 original input clauses,
extract physical initial deck with original frozen schema/independent quotient
reconstruction, replay all667 training cells and hypotheses, freeze training-only
bijective source-input renaming, predict all360 reserved ciphertext cells from
supplied source inputs. A SAT assignment or supplied-key test alone is not
recovery. UNKNOWN/no physical key means gatefails, no actual Eyes fit. Unexpected
UNSAT conflicts with existing independently verified source SAT certificate and
must be investigated. Actual fitting requires a separately registered next step.

Sole actual analysis corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw zero-based/header-inclusive/half-open, payload raw-1. All corpus1036 cells
and source topology were previously exposed, no blind historic forecast/null
p-value. Independently audit statuses/models/logs/terminal container/resources/
hashes and precise scope. Add ledger entry and run baseline verify afterward.
