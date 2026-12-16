# Two rotation amounts on a five-step clock

Follow fresh_inputs.md with the 60 repeat-supported equality hypotheses,
all nine raw[h,end) panels and a common starting phase. Test both h=0 and
h=1, with no preceding history in either case. Inputs are any subset of
at most 37 fixed slots. Only previously displayed labels may be permuted.
This is a time-driven model. It differs from hiding the previous card and
from using the input class to choose the next rotation.

For nonzero total stride, normalize the sum to five. Choose which of the
other four moves differ from the first. Each nonempty choice allows 82
distinct second moves after excluding the constant sequence. This gives
1 + 15*82 schedules. A zero total is excluded as in fresh_inputs.md.

The first two runs only use first occurrences. Later runs also propagate
the following necessary condition. When a tie fixes an underlying read to
a particular label at one end, its rank plus the clock difference at the
other end must contain a label admissible there. A repeated display admits
any label previously displayed in that panel. Each forbidden label gives
a forbidden relative translation for the two groups. A forbidden zero
within a group rejects the schedule. The remaining bans include every
rank collision.

With zero, one or two spare inputs, the final search calculates the full
set of possible placements for each remaining group. For each prefix of
groups visited, their possible ranks together must cover at least as many
positions as they have cards. A failure rejects the node by the pigeonhole
principle. This pruning only uses necessary conditions. Even a complete
placement would need further checks. A capped search proves nothing.

## Reproduce from repository root in PowerShell

    foreach ($name in 'inputs','slots','hall','cover') {
        uv.exe run --no-project --with ziglang python -m ziglang cc -O3 -march=native -shared "experiments/fresh_$name.c" -o "$env:TEMP\fresh$name.dll"
    }
    foreach ($name in 'two','two_retry','hall','cover','controls','cover_audit') {
        uv.exe run --no-project python -B "experiments/fresh_$name.py"
    }

Node caps per remaining schedule are 60000, 3000000, 1000000 and 10000000.
The coverage audit rebuilds the schedule universe by permuting multisets,
checks that every timeout enters the next stage and lists all unresolved
moves. The controls use seed 2132 and the same frozen ties on synthetic
panels of the original lengths. They check acceptance with known placements
pinned, not blind recovery. Independent Python enumeration checks the first
three groups at caps 30 and 37. The trials concern feasibility on previously
exposed data. There is no statistical selection or held-out prediction.
