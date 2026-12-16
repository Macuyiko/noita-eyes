"""Fixed-start one-card automata coupled to the same full-model input selectors."""
import concurrent.futures,hashlib,json,random,subprocess,time
from run import HERE,ROOT,PARENT,BASE,TOOLS,IMAGE,K,Q,sha,entry,step
FOLDER=HERE/'tracks'
def edges(v,heads,hit):
    # (matched selector, successor); None denotes all remaining selectors.
    if hit:
        return [(v,(v+41)%83)] if v in heads else []
    partner=(v-33)%83
    out=[(partner,(partner+8)%83)] if partner in heads else []
    if set(heads)-{v,partner}: out.append((None,(v+8)%83))
    return out
def project(row,heads,c,start):
    layers=[{start}]; trans=[]
    for output,hs in zip(row,heads):
        e={v:edges(v,hs,output==c) for v in layers[-1]}
        trans.append(e);layers.append({u for choices in e.values() for _,u in choices})
    for t in reversed(range(len(row))):
        layers[t]={v for v in layers[t] if any(u in layers[t+1] for _,u in trans[t][v])}
    return layers,trans
def encode(meta,p,rows,base_n,known_paths=None):
    cs=[];serial=base_n; assignments={}
    tset={a[0] for h in range(K) if (a:=entry(p,h))}
    assert len(tset)==1
    third=tset.pop()
    for i,(path,row) in enumerate(zip(meta['paths'],rows,strict=True)):
        domain=[range(K),[Q],[third]]+[range(K)]*(len(row)-3)
        cs.append((meta['heads'][path[2]][third],))
        for label,start in [(5,p),(66,14)]:
            layers,trans=project(row,domain,label,start)
            xs=[]
            for t,positions in enumerate(layers):
                layer={}
                for v in sorted(positions):
                    serial+=1;layer[v]=serial
                    if known_paths is not None: assignments[serial]=(known_paths[i][label][t]==v)
                xs.append(layer)
            if start not in xs[0]:
                cs.append(())
                continue
            cs.append((xs[0][start],))
            for t,(out,e) in enumerate(zip(row,path)):
                hs=meta['heads'][e]
                if out==label:
                    cs.extend([(-hs[v],) for v in domain[t] if v not in xs[t]])
                for v,x in xs[t].items():
                    if out==label:
                        cs.append((-x,hs[v]))
                    elif v in domain[t]:
                        cs.append((-x,-hs[v]))
                    passive=(v-33)%83
                    for h,u in trans[t][v]:
                        condition=() if out==label else ((hs[passive],) if h is None and passive in domain[t] else (-hs[h],) if h is not None else ())
                        rhs=(xs[t+1][u],) if u in xs[t+1] else ()
                        cs.append((-x,*condition,*rhs))
    return serial,cs,assignments

def main():
    FOLDER.mkdir(exist_ok=True)
    roots=list(map(int,json.loads((HERE/'audit.json').read_text())['open_root_to_third']))
    meta=json.loads((BASE/'actual_schema.json').read_text());rows=meta['rows']
    body=(PARENT/'base/payload').read_bytes()
    script=(HERE/'solve.sh').read_text().replace(' 120 /opt',' 240 /opt')
    (FOLDER/'solve.sh').write_bytes(script.encode())
    def solve(p):
        basehead=(HERE/f'q{p}.header').read_text().split()
        base_n=int(basehead[2]);n,cs,_=encode(meta,p,rows,base_n)
        # Full-size, same known-root geometry, reachable-head controls.
        rng=random.Random(10131+p)
        key=list(range(83));rng.shuffle(key)
        for r,c in [(14,66),(p,5)]:
            k=key.index(c);key[r],key[k]=key[k],key[r]
        first=rng.sample([h for h in range(K) if entry(p,h)],9)
        cases=[];states=[];truth={}
        for path,row,h in zip(meta['paths'],rows,first):
            d=key.copy();ct=[];known={c:[d.index(c)] for c in [5,66]}
            for e,v in zip(path,[h,Q,entry(p,h)[0]]+[rng.randrange(K) for _ in row[3:]]):
                truth[meta['heads'][e][v]]=True;ct.append(d[v]);d=step(d,v)
                for c in known:known[c].append(d.index(c))
            cases.append(ct);states.append(known)
        _,planted,aux=encode(meta,p,cases,base_n,states)
        truth.update(aux)
        assert all(any(truth.get(abs(v),False)==(v>0) for v in cl) for cl in planted)
        suffix=(HERE/f'q{p}.units').read_bytes()+b''.join((' '.join(map(str,c))+' 0\n').encode() for c in cs)
        head=f'p cnf {n} {int(basehead[3])+len(cs)}\n'.encode()
        (FOLDER/f'q{p}.units').write_bytes(suffix);(FOLDER/f'q{p}.header').write_bytes(head)
        dig=hashlib.sha256(head);dig.update(body);dig.update(suffix)
        cmd=['docker','run','--rm','--cpus=1','--memory=5g','--name',f'eyes-n1013-track{p}','--mount',f'type=bind,source={FOLDER},target=/out','--mount',f'type=bind,source={PARENT/"base"},target=/case,readonly','--mount',f'type=bind,source={TOOLS},target=/tools,readonly','--entrypoint','/bin/sh',IMAGE,'/out/solve.sh',str(p)]
        start=time.monotonic()
        with (FOLDER/f'q{p}.log').open('wb') as log:rc=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,timeout=450).returncode
        txt=(FOLDER/f'q{p}.log').read_text()
        assert dig.hexdigest()+'  /tmp/case.cnf' in txt
        verified=rc==20 and txt.count('s VERIFIED')==2 and 'verify_exit 20' in txt
        res=dict(root5=p,verified=verified,rc=rc,seconds=time.monotonic()-start,extra_vars=n-base_n,extra_clauses=len(cs),planted_key_sha256=hashlib.sha256(bytes(key)).hexdigest(),cnf_sha256=dig.hexdigest(),proof_sha256=sha(FOLDER/f'q{p}.lrat') if verified else None)
        (FOLDER/f'q{p}.json').write_text(json.dumps(res,indent=2));print(p,res['rc'],verified,flush=True)
        return res
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        results=list(pool.map(solve,roots))
    (FOLDER/'result.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':main()
