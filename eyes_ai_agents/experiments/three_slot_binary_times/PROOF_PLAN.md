# Try to certify PaInleSS's edge-H verdict

Keep the exact audited actual CNF and cap38. Use the existing N859
proof-enabled Kissat build, one worker, seed 0, UNSAT configuration,
90s native and 110s outside. Run one trial. For an UNSAT trace run the
independent DRAT checker with 180s native and 205s outside. A timeout
stays unresolved, even if two versions of Kissat report UNSAT. The
bit-width change and positive controls were already checked in the
binary pilot. Full 1,036 cells exposed, E2 body raw [3:118), 30 ties.
