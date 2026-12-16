from reference import *
from pathlib import Path
sys.path.insert(0,str(HERE.parent/'r3_shared_prefix'))

def run():
    c=load_corpus();checks=[]
    config={tuple(map(int,l.split()[:3])):tuple(map(int,l.split()[3:])) for l in (HERE/'eyes.jobs').read_text().splitlines()}
    names=list(c)
    def support(a,b,k,s,G,permitted):
        R=tuple((i+s)%83 for i in range(83));ident=tuple(range(83));row=(a,b)
        def visit(j,t,deck,slots):
            if t==len(row[j]):
                if j:return True
                return visit(1,0,ident,slots)
            c=row[j][t]
            for z in (0,1):
                if not (int(permitted[j][t])>>z&1):continue
                restricted=set(deck[:1] if z else deck[1:k])
                possible=slots.get(c,restricted)&restricted
                if not possible:continue
                r=dict(slots);r[c]=possible
                singles=[next(iter(ss)) for ss in r.values() if len(ss)==1]
                if len(singles)!=len(set(singles)):continue
                blocked=set(singles)
                r={i:(ss-blocked if len(ss)>1 else ss) for i,ss in r.items()}
                if not all(r.values()):continue
                # Global distinctness is necessary at either terminal.
                if t==len(row[j])-1:
                    pending=sorted(r.values(),key=len)
                    def match(v,taken):
                        if v==len(pending):return True
                        return any(match(v+1,taken|{q}) for q in pending[v]-taken)
                    if not match(0,set()):continue
                if visit(j,t+1,tuple(deck[p] for p in (G if z else R)),r):return True
            return False
        return visit(0,0,ident,{})
    for setting,files in [((3,17,17),('core3.json','fork8.out')),((4,11,11),('core4.json','fork_restrict.out'))]:
        family,s,k=setting
        source=[l.split() for l in (HERE/files[1]).read_text().splitlines() if tuple(map(int,l.split()[:3]))==setting]
        for obj in json.loads((HERE/files[0]).read_text()):
            a,b=obj['panels'];t=obj['start'];h=obj['count']
            record=next(l for l in source if tuple(map(int,l[3:7]))==(a,b,t,h))
            p,q=(a,b)
            raw=c[names[p]][t+1:t+h+1],c[names[q]][t+1:t+h+1]
            assert c[names[p]][1:t+1]==c[names[q]][1:t+1]
            if family==3:
                rules=['3'*h,'3'*h];panel=1
                for z in (0,1):
                    permitted=[list(x) for x in rules];permitted[panel][0]=str(1<<z)
                    assert support(*raw,k,s,config[setting],permitted)==bool(int(record[9][0])>>z&1)
                checks.append([setting,names[p],names[q],record[9][0]])
            else:
                original=next(l.split() for l in (HERE/'fused.out').read_text().splitlines() if tuple(map(int,l.split()[:3]))==setting)
                rules=[original[7+j][t:t+h] for j in (a,b)]
                assert not support(*raw,k,s,config[setting],rules)
                first=next(l.split()[3:] for l in (HERE/'first.mask').read_text().splitlines() if tuple(map(int,l.split()[:3]))==setting)
                allrows=[c[x][1:] for x in names]
                assert possible(allrows,k,s,config[setting],first)
                for label,restricted in zip((a,b),rules):
                    for i,h in enumerate(restricted):
                        if h=='3':continue
                        flag=list(first[label]);flag[t+i]=str(int(flag[t+i])&(3^int(h)))
                        masked=first[:];masked[label]=''.join(flag)
                        assert not possible(allrows,k,s,config[setting],masked)
                checks.append([setting,names[p],names[q],rules])
    print(checks)
    (HERE/'literal_checks.json').write_text(json.dumps(checks,indent=2))
if __name__=='__main__':run()


