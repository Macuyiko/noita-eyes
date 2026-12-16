import runpy

from run import HERE,read,sha


audit = read(HERE/"audit.json")
assert audit["status"]=="PASS"
assert all(sha(HERE/path)==digest for path,digest in audit["hashes"].items())
assert [r["longest"] for r in audit["policies"]]==[1,1,1,1,14,14]
assert all(r["literal"]==13 for r in audit["policies"][-2:])
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
register("N971",[
    "N972","Reversible visible-suffix memory exclusions and three-state stutter witness","OBSERVED",
    "Full1036; E1/W1 raw36 unequal26/20 followed by same13. If14 corresponding inputs "
    "equal, any finite reversible predictive machine needs state beyond last13 I/O; "
    "reverse-read uniqueness reduces output-only proof to raw36 single tie. "
    "N604 perfect iso+stutter map51->26->20 fixes W1[37:51), at least3 predictive "
    "states share same14 I/O. H3/H5 alone certify3 at suffix1. Six scans24752 each "
    "length1..32, fixed paths audited and positive/negative controls. "
    "Conditional bounds, no historical key/plaintext. AuditSHA256="+sha(HERE/"audit.json"),
    "experiments/perfect_iso_visible_suffix/RESULTS.md",
    "For stutter-compatible models maintain genuine hidden state over the observed identical suffix."
],HERE,"audit.json")
