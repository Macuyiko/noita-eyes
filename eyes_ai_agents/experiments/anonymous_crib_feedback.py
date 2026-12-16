from anonymous_crib_transport import *
def propagate(rows,size,groups,crib,common):
    derived=[]
    sizes=[]
    for step in range(sum(map(len,rows.values()))+1):
        fresh=[]
        status=check(rows,size,groups+derived,crib,common,learned=fresh)
        if status!="OPEN" or not fresh:return dict(status=status,added_groups=sizes)
        sizes.append(len(fresh))
        derived.extend(fresh)
    raise AssertionError("each step must reduce the number of equality classes")

if __name__=="__main__":
    # Common deck: equal first output forces equal first input and update,
    # then equal second output forces equal second input despite the wildcards.
    control=propagate({"a":[0,1,2],"b":[0,1,2]},3,[],[("a",3,"a"),("b",3,"b")],True)
    assert control["status"]!="OPEN" and control["added_groups"]
    assert propagate({"a":[0,1,2],"b":[0,1,2]},3,[],[("a",3,"a"),("b",3,"a")],True)["status"]=="OPEN"
    results={}
    for p,g in policies.items():
        if p=="full139":continue
        for c in ("blank","joint"):
            for common in (False,True):
                key=f"{p}/{c}/{common}"
                results[key]=propagate(rows,83,g,cases[c],common)
                print(key,results[key],flush=True)
    (here/"anonymous_crib_feedback.json").write_text(json.dumps(dict(results=results,
        hashes={str(p.relative_to(repo)):hashlib.sha256(p.read_bytes()).hexdigest() for p in
            [src for src in (Path(__file__),here/"anonymous_crib_transport.py",here/"switched_symbol_classes/run.py",corpus,policyfile,repairfile)]}),indent=2))
