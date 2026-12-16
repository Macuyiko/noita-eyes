import runpy

from check import HERE,read,sha


result = read(HERE/"audit.json")
assert result["status"]=="PASS" and result["body_cells"]==1009
assert result["capacity"]==[27,9,4] and result["min_cost"]==9
assert all(sha(HERE/name)==v for name,v in result["hashes"].items())
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
register("N976",[
    "N977","One-parent fixed XGAK recipe replays all nine full bodies","COMPATIBLE",
    "Full1036 raw3 body1009. Pooled next-use anonymous chains yield full W3. "
    "Freeze27spare9head4tail leaves plus parent; bidirectional planted gate "
    "and8 complete actual panels pass. Independent aligned recipe/replays, "
    "separate entry decks,39 inputs used. Saved words violate72/93 proposed "
    "ties even up to permitted local renaming. Shared pair blind control UNKNOWN "
    "actual unrun. Nine-leaf W3 replay, minimum open. Exact3 catalogue44/18run "
    "solver-only negatives provisional. No historical PT. AuditSHA256="+sha(HERE/"audit.json"),
    "experiments/three_slot_three_attachments/RESULTS.md",
    "Use independent key evidence or solve common-entry and input-tie constraints with the exact pooled model."
],HERE,"audit.json")
