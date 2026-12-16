# Locate the width-27 continuation contradiction

After the frozen eight-column test, probe the same width-27 target branch
with one through seven extra columns, in increasing order. Use exact
constraints and no hints with CP-SAT 9.15.6755, 16 workers, and 12 seconds
per probe. Stop at the first INFEASIBLE result. The eight-column exclusion
is already recorded. A cap at an earlier depth leaves the earliest failure
uncertain. Require physical replay of any SAT prefix, and seek an independent
certificate for the contradiction. This is a retrospective localization on
the exact same sole raw-23 branch.
