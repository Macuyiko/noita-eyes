from window_singleton_recovery import *
audit=ct.CDLL(str(Path(tempfile.gettempdir())/"eyes_singleaudit1460.dll"))
rng=random.Random(146001)
# Independent physical-slot implementation of the prefix filter.
def reference(panels,geometry,q,domains):
    domains=[set(z) for z in domains]
    for _ in range(4):
        old=list(map(len,domains))
        for row in panels:
            slot=list(range(83))
            for x in row:
                domains[x].intersection_update(slot[h] for h in heads)
                if not domains[x]:return None
                if slot[q] in domains[x]:
                    if len(domains[x])>1:break
                    for a,b in (geometry[:2],geometry[2:]):slot[a],slot[b]=slot[b],slot[a]
                slot=slot[-25:]+slot[:-25]
        if old==list(map(len,domains)):break
    return domains

passed=failed=0
for k in range(48):
    geom=rng.sample(range(83),4);q=rng.choice(heads);deck=rng.sample(range(83),83)
    plain=[[rng.choice(heads) for _ in row] for row in rows]
    panels=[code(deck,geom,q,p,False) for p in plain]
    known=[deck.index(x) for x in range(83)]
    dom=[set(rng.sample(range(83),rng.randrange(4)))|{known[x]} for x in range(83)]
    if k%2: # Remove a true binding at the initial cell; only unreadable slots remain.
        dom[panels[0][0]]=set(range(25,50))
    expected=reference(panels,geom,q,dom)
    packed=(ct.c_uint8*(83*83))(*(int(i*25%83 in ds) for ds in dom for i in range(83)))
    out=(ct.c_uint8*(83*83))()
    audit.init((ct.c_int*1440)(*(x for row in panels for x in row+[-1]*(160-len(row)))))
    ok=audit.partial((ct.c_int*9)(*map(len,panels)),*[s*inv%83 for s in geom],q*inv%83,packed,out)
    assert bool(ok)==(expected is not None)
    if ok:
        assert all({i*25%83 for i in range(83) if out[83*x+i]}==expected[x] and known[x] in expected[x] for x in range(83))
        passed+=1
    else:failed+=1
report=dict(checked=passed+failed,valid=passed,contradictions=failed,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__),here/"window_singleton_audit.c",here/"window_singleton_recovery.c",here/"window_singleton_recovery.py")})
(here/"window_singleton_audit.json").write_text(json.dumps(report,indent=2))
print(passed,failed)
