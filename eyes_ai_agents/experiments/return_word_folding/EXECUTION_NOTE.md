# Lookup caching correction

The first invocation rebuilt the full graph adjacency dictionary on every word
query. This is avoidable repeated work and could also leave the intended total
per-case60second budget unenforced outside the folding phase. The matching live
Python process was explicitly identified and stopped, not restarted because a
poll timed out. No complete actual-case output or result file had been observed;
its exact target-evaluation phase is not assumed. Initial code is preserved as
run.lookup_initial.py. Cache the same adjacency once per analysis and apply
the same60second guard to the query phase. No input, seed, relation, fold, query,
budget increase, source assignment or scientific acceptance condition changed.
