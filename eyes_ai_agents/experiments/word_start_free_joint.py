"""Join free word-entry bits across all panels by sharing the within-word cipher tables."""
import csv,json,random
from collections import defaultdict,Counter
from pathlib import Path
from hashlib import sha256
from pysat.card import CardEnc
from pysat.solvers import Cadical195
from word_start_memory import chunks,minimum,compatible
from word_prefix_reset_fields import tokenize

def candidates(text_fields,langs,rows,visible):
    choices={k:[] for k in rows}
    seen=defaultdict(set)
    for col,lang in enumerate(langs,1):
        for field in text_fields:
            if len(field)<=col:continue
            edges,starts=tokenize(field[col],visible)
            for n,row in rows.items():
                for offset in starts:
                    if offset+len(row)>len(edges):break
                    ws=chunks(edges,offset,row)
                    if minimum(ws)>2:continue
                    sig=tuple(tuple(w) for w in ws)
                    if sig in seen[n,lang]:continue
                    seen[n,lang].add(sig)
                    choices[n].append(((lang,field[0],offset),sig))
    return choices

def join(choices,root_only,budget,common_first=False,states=2):
    if any(not opts for opts in choices.values()):return dict(status=False,reason='empty_panel_domain')
    ids={};cnf=[]
    def var(key):
        if key not in ids:ids[key]=len(ids)+1
        return ids[key]
    left=defaultdict(set);right=defaultdict(set);refs={}
    for n,opts in choices.items():
        sels=[]
        for i,(tag,words) in enumerate(opts):
            sel=var(('sel',n,i));sels.append(sel)
            for j,word in enumerate(words):
                activ=[]
                for bit in range(states):
                    if j==0 and bit and common_first:continue
                    act=var(('word',bit,word[:1] if root_only else word))
                    if act not in refs:
                        refs[act]=True;prefix=''
                        for a,c in word:
                            m=var(('edge',bit,prefix,a,c))
                            cnf.append([-act,m]);left[bit,prefix,a].add(m);right[bit,prefix,c].add(m)
                            if root_only:break
                            prefix+=a
                    activ.append(act)
                cnf.append([-sel,*activ])
        cnf.append(sels)
    top=len(ids)
    for group in [*left.values(),*right.values()]:
        if len(group)>1:
            enc=CardEnc.atmost(sorted(group),1,top_id=top);top=enc.nv;cnf.extend(enc.clauses)
    with Cadical195(bootstrap_with=cnf) as sat:
        sat.conf_budget(budget);ok=sat.solve_limited();result=dict(status=ok,conflicts=sat.accum_stats()['conflicts'])
        if ok:
            vs=set(sat.get_model());picked={};bybit=[[] for _ in range(states)]
            for n,opts in choices.items():
                i=next(i for i in range(len(opts)) if ids['sel',n,i] in vs);tag,words=opts[i];bits=[]
                for j,w in enumerate(words):
                    v=w[:1] if root_only else w
                    bit=next(bit for bit in range(states) if not(common_first and not j and bit) and ids['word',bit,v] in vs)
                    bits.append(bit);bybit[bit].append(v)
                picked[n]=dict(source=tag,bits=bits)
            assert all(compatible(ws) for ws in bybit)
            result['witness']=picked
    return result

def plant(visible,fields,rows):
    rng=random.Random(2017);maps={};avail=defaultdict(lambda:list(range(83)));out={}
    sources=[r for r in fields if r[0].startswith('bookdesc') and len(tokenize(r[1],visible)[0])>=136]
    for i,(n,ct) in enumerate(rows.items()):
        field=sources[i%len(sources)];edges,_=tokenize(field[1],visible)
        ws=chunks(edges,0,ct);pw=[]
        for j,w in enumerate(ws):
            bit=rng.randrange(2) if j else 0;prefix='';res=[]
            for a,_ in w:
                key=bit,prefix,a
                if key not in maps:
                    pool=avail[bit,prefix];maps[key]=pool.pop(rng.randrange(len(pool)))
                res.append((a,maps[key]));prefix+=a
            pw.append(tuple(res))
        out[n]=[(('en',field[0],0),tuple(pw))]
    return out

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'book_source/resources/common.csv',here/'word_start_memory.py',here/'word_prefix_reset_fields.py',Path(__file__)]
    panels={n:w[1:] for n,w in json.loads(files[0].read_bytes())['full'].items()}
    with files[1].open(encoding='utf-8-sig',newline='') as fh:
        reader=csv.reader(fh);langs=next(reader)[1:12];fields=list(reader)
    out={}
    for visible in (True,False):
        pos=plant(visible,fields,panels)
        assert join(pos,False,60000,True)['status'] is True
        options=candidates(fields,langs,panels,visible);results={}
        for lang in [*langs,'all']:
            selected={n:[(tag,w) for tag,w in opts if lang=='all' or tag[0]==lang] for n,opts in options.items()}
            root=join(selected,True,60000);res=dict(root=root,count={n:len(v) for n,v in selected.items()})
            if root['status'] is not False:
                res['full']=join(selected,False,60000)
                if res['full']['status'] is True:res['same_first']=join(selected,False,60000,True)
            results[lang]=res
            print(visible,lang,root['status'],res.get('full',{}).get('status'),res.get('same_first',{}).get('status'),flush=True)
        out[str(visible)]=results
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='Raw1 bodies, previously exposed English and ten other archived localization columns. Independent word-initial field choices, one common reversible prefix-dependent cipher per word-entry bit. Each word can select bit arbitrarily incl panel starts unless same_first; root-only drops all reads after first letter of each word. Exact SAT negatives, 60000 conflicts per case. Shared-bit positive replay generated from nine book fields.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))

