"""First-letter capacity join with exact higher-prefix refinement and minimal conflicting panels."""
from collections import defaultdict,Counter
from itertools import combinations
from hashlib import sha256
from pathlib import Path
import csv,json
from pysat.card import CardEnc
from pysat.solvers import Cadical195
from word_start_memory import chunks,minimum
from word_prefix_reset_fields import tokenize

def degree(pairs):
    return max(max(Counter(a for a,c in pairs).values()),max(Counter(c for a,c in pairs).values()))

def collect(fields,langs,rows,visible):
    opts={n:[] for n in rows};seen={n:set() for n in rows}
    for col,lang in enumerate(langs,1):
        for field in fields:
            if len(field)<=col:continue
            edges,starts=tokenize(field[col],visible)
            for n,row in rows.items():
                for offset in starts:
                    if offset+len(row)>len(edges):break
                    ws=chunks(edges,offset,row);pairs=frozenset(w[0] for w in ws)
                    if degree(pairs)>3:continue
                    sig=tuple(tuple(w) for w in ws)
                    if sig in seen[n]:continue
                    seen[n].add(sig)
                    opts[n].append(((lang,field[0],offset),pairs,sig,minimum(ws)))
    return opts

def search(opts,k,full,small=False):
    ids={};cnf=[]
    def var(key):
        if key not in ids:ids[key]=len(ids)+1
        return ids[key]
    left=defaultdict(set);right=defaultdict(set);choices={}
    for n,options in opts.items():
        choices[n]=[];unique=set()
        for i,(tag,pairs,ws,d) in enumerate(options):
            if (full and d>k) or degree(pairs)>k:continue
            if not full and pairs in unique:continue
            unique.add(pairs);sel=var(('sel',n,i));choices[n].append((sel,i))
            for a,c in pairs:
                edge=var(('edge',a,c));cnf.append([-sel,edge]);left[a].add(edge);right[c].add(edge)
        cnf.append([-var(('panel',n)),*[x for x,_ in choices[n]]])
    top=len(ids)
    for group in [*left.values(),*right.values()]:
        if len(group)>k:
            enc=CardEnc.atmost(sorted(group),k,top_id=top);top=enc.nv;cnf.extend(enc.clauses)
    with Cadical195(bootstrap_with=cnf) as sat:
        def feasible(ns):
            sat.conf_budget(30000)
            return sat.solve_limited(assumptions=[ids['panel',n] for n in ns])
        ns=list(opts)
        for turn in range(120):
            ok=feasible(ns)
            if ok is not True:
                result=dict(status=ok,rounds=turn+1)
                if small and ok is False:
                    for m in ns.copy():
                        subset=[i for i in ns if i!=m]
                        if feasible(subset) is False:ns=subset
                    result['core']=ns
                return result
            vs=set(sat.get_model())
            picked={n:next((s,i) for s,i in choices[n] if s in vs) for n in ns}
            def cost(names):
                return minimum([w for n in names for w in opts[n][picked[n][1]][2]])
            if not full or cost(ns)<=k:
                return dict(status=True,rounds=turn+1,word_states=cost(ns),witness={n:opts[n][i][0] for n,(s,i) in picked.items()})
            # A failed subset cannot become valid by adding more panels.
            core=ns.copy()
            for m in ns:
                sub=[n for n in core if n!=m]
                if sub and cost(sub)>k:core=sub
            sat.add_clause([-picked[n][0] for n in core])
        return dict(status=None,rounds=120)

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'book_source/resources/common.csv',here/'word_start_memory.py',here/'word_prefix_reset_fields.py',Path(__file__)]
    panels={n:w[1:] for n,w in json.loads(files[0].read_bytes())['full'].items()}
    with files[1].open(encoding='utf-8-sig',newline='') as fh:
        reader=csv.reader(fh);langs=next(reader)[1:12];fields=list(reader)
    out={}
    for visible in (True,False):
        opts=collect(fields,langs,panels,visible);out[str(visible)]={}
        for k,full in [(2,False),(3,True)]:
            v=search(opts,k,full,small=k==2)
            out[str(visible)][str(k)]=v
            print(visible,k,v,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='Same raw1 bodies and normalized source offsets. For k2 check every candidate using word initials only; each selected plaintext initial/cipher-eye pair consumes an edge of the shared bipartite graph. Arbitrary bits are possible on initials iff max degree <=2. k3 full checks use all words, refine via exact minimum. Per solve cap 30000 conflicts / 120 model iterations.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
