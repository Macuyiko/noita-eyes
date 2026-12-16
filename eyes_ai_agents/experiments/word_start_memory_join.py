"""Require one shared reversible mapping across independently placed localization excerpts."""
import csv,json,itertools
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
from word_start_memory import chunks,fixed
from word_prefix_reset_fields import tokenize

def relations(ws,rule):
    f={};r={};bit=0
    for word in ws:
        pre=''
        for a,b in word:
            f[bit,pre,a]=b;r[bit,pre,b]=a;pre+=a
        bit=1-bit if rule=='alternate' else sum(a!=' ' for a,b in word)%2
    return f,r

def compatible(left,right):
    for a,b in zip(left,right):
        if any(b.get(k,v)!=v for k,v in a.items()):return False
    return True

def join(groups,names,unify_language=False):
    def go(todo,known,choices,lang):
        if not todo:return choices
        n=todo[0]
        for tag,m in groups[n]:
            if unify_language and lang is not None and tag[0]!=lang:continue
            if compatible(m,known):
                ans=go(todo[1:],(known[0]|m[0],known[1]|m[1]),choices+[tag],tag[0])
                if ans is not None:return ans
        return None
    return go(sorted(names,key=lambda n:len(groups[n])),({},{}),[],None)

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'book_source/resources/common.csv',here/'word_start_memory.py',here/'word_prefix_reset_fields.py',Path(__file__)]
    panels={n:w[1:] for n,w in json.loads(files[0].read_bytes())['full'].items()}
    with files[1].open(encoding='utf-8-sig',newline='') as fh:
        reader=csv.reader(fh);langs=next(reader)[1:12];fields=list(reader)
    ans={}
    for visible in (True,False):
        groups={mode:{n:[] for n in panels} for mode in ['alternate','previous_length']}
        for col,lang in enumerate(langs,1):
            for field in fields:
                if len(field)<=col:continue
                edges,starts=tokenize(field[col],visible)
                for n,row in panels.items():
                    for start in starts:
                        if start+len(row)>len(edges):break
                        ws=chunks(edges,start,row)
                        for rule,g in groups.items():
                            if fixed(ws,len(row)*2//3,rule)[1]:
                                g[n].append(((lang,field[0],start,n),relations(ws,rule)))
        for rule,g in groups.items():
            nms=list(panels)
            counts={n:len(v) for n,v in g.items()}
            failed=[];witness=join(g,nms)
            if witness is None:
                for size in range(1,len(nms)+1):
                    failed=[subset for subset in itertools.combinations(nms,size) if join(g,subset) is None]
                    if failed:break
            ans[str((visible,rule))]=dict(counts=counts,joint=witness,common_language=join(g,nms,True),smallest_conflicts=failed)
            print(visible,rule,'joint',witness,'first conflicts',failed[:2],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=ans,coords='All nine previously exposed raw1 panels. Join full surviving placements under identical per-prefix/bit maps and inverse maps; even different source languages allowed per panel in unrestricted join. Coordinates are normalized word-start character offsets.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
