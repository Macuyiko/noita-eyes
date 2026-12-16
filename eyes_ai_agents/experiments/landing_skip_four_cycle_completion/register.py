import runpy

from run import HERE,read,sha


audit = read(HERE/"audit.json")
assert audit["status"]=="PASS"
assert all(sha(HERE/path)==digest for path,digest in audit["hashes"].items())
assert [r["mode_skip"] for r in audit["cases"][-2:]]==[0,2]
assert all(s["states_checked"]==251822 for r in audit["cases"] for s in r["stats"])
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
register("N969",[
    "N970","Complete order-four landing-skip Eyes books and same-mode ambiguity","OBSERVED",
    "Full1036/1009/all93. Exact fourth-label domains then greedy cycle pack,37-color "
    "grouping,fixed matching and disjoint-cycle fill. Two true full37-input Eyes books "
    "each mode0/2 skips. All251822 input-state transitions/inverses per book,all37 used "
    "and exact corpus replay independently verified. Recolor preserves modes and ties "
    "but changes input equality E1[63]/W1[89] or E1[11]/[33], proving non-identification. "
    "Two full alternate37-input controls from17/21 sources. Exposed fit, no historical "
    "key/plaintext. AuditSHA256="+sha(HERE/"audit.json"),
    "experiments/landing_skip_four_cycle_completion/RESULTS.md",
    "A historical solution needs an independent identifying constraint beyond the order-four fit."
],HERE,"audit.json")
