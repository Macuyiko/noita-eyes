# Refit the fixed one-parent recipe with all N933 ties

Keep the complete N977 slot recipe with 27 spare,
nine head and four tail leaves, plus the parent.
Keep independent entry decks. Enforce the N933
input equalities during full-body routing.
There are two disconnected groups of affected
panels: H1 within E2 and the joint H2/H3 group
E4/E5/W4. Use one solver instance per group.
Combine with N977's untouched independent replays
only if both groups yield complete witnesses.

Retain unnamed generic next-use chains and couple
forward and reflected reverse routing. For intra-panel
ties, uniquely identify each chain by its root index.
For cross-panel ties, assign a shared physical input
number to each chain, restricted to its pool, with
injectivity among chain roots in each panel. Every
tied cell must have equal code. For each contiguous
aligned window, also identify finite next-use arcs
whose endpoints lie in the matched windows. These are
necessary consequences of equal input words.

For each group, create one complete planted source with
the corresponding tied input positions merged, using
seed 978000 or 978001 and the archived initial decks.
Require pinned verification and 16-worker blinded
full replay within 60 seconds before the actual group.
Run eligible actual cases with 16 workers for 60
seconds. A timeout stays open. Require an independent
proof before claiming incompatibility. No common reset,
word crib or language assumption. All 1,036 cells remain
in the analysis, with explicit raw-3 body and zero-based
header-inclusive half-open coordinates. All were exposed.
