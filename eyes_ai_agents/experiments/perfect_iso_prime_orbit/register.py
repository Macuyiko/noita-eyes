import runpy

from run import HERE,read,sha


audit = read(HERE/"audit.json")
assert audit["status"]=="PASS"
assert all(sha(HERE/path)==digest for path,digest in audit["hashes"].items())
assert audit["stutter"]==dict(left=["E1",36,39],right=["W1",36,39],
                            pairs=[[26,20],[14,14],[21,21]])
assert audit["exact_state_counts"]["best_panel_A"]==653837184000
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
register("N972",[
    "N973","Three stutter ties force prime83 group and exact state fibres","OBSERVED",
    "General N604 minimum regular machine plus one full83 visible orbit. Three stutter ties "
    "E1/W1[36:39) fix14,21 move26->20, exclude affine, prime-degree classification A83/S83 "
    "with no projective83. Faithful image => exact group. Given cipher and known words, "
    "14-cell suffix73!/2 or73! states, best W4 alone at least653837184000, common-start "
    "W4+E5 uniquely determines state. 511 subsets each entry; explicit small affine and "
    "A/S controls, scope stronger/weaker than N35 by premise. No historic plaintext. AuditSHA256="+sha(HERE/"audit.json"),
    "experiments/perfect_iso_prime_orbit/RESULTS.md",
    "A transitive83 model with the stutter needs full alternating or symmetric predictive state; use joint panels for state identification."
],HERE,"audit.json")
