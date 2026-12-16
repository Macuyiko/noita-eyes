# Exact joint turn and chart search with bounded phases

Use the same signed wheel but store each offset directly in `[0,83)`.
Each step has a single wrap bit and each read computes a physical slot
from the common chart and that offset. Enforce one shared sign per fixed
read slot. Quotient reflection by making the first E1 turn positive.
The first-level solver used an unbounded turn tally and separate
quotients. The bounded encoding seeks the same mechanism.

Use N1195's exposed width-27 step-30 raw-0 control and width-37 step-37
raw-1 control with their matching Eyes subsets. This keeps one width and
framing from each branch. Both panels and candidate lengths are frozen.
Attempt each matched pair at depth 24, then 42, then full length, with
16 workers and 15, 30 and 60 seconds per solve. Eyes runs only after a
same-depth control yields a valid key. Stop a setting at a cap or proved
infeasibility. Save actual presolve and search diagnostics. Freeze
prefix keys for unrefitted reserve replay. Compare control slots to truth
up to whole-wheel reflection. Test the physical encoding against exact
tiny keys. All target data are retrospective. The sole target corpus
is data/corpus.json.
