"""Constructive three-state search on subsets of catalog candidates; never use subset failure as exclusion."""
from pathlib import Path
from hashlib import sha256
import csv,json
from word_start_joint_degree import collect
from word_start_free_joint import join
from word_start_memory import minimum
if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'book_source/resources/common.csv',here/'word_start_joint_degree.py',here/'word_start_free_joint.py',here/'word_start_memory.py',Path(__file__)]
    panels={n:w[1:] for n,w in json.loads(files[0].read_bytes())['full'].items()}
    with files[1].open(encoding='utf-8-sig',newline='') as fh:
        reader=csv.reader(fh);langs=next(reader)[1:12];fields=list(reader)
    out={}
    for visible in (True,False):
        opts=collect(fields,langs,panels,visible)
        runs={}
        for family,limit in [('jp',80),('all',60),('all',180)]:
            selected={}
            for n,vals in opts.items():
                vals=[(tag,ws) for tag,pairs,ws,d in vals if d<=3 and (family=='all' or tag[0]==family)]
                selected[n]=sorted(vals,key=lambda v:len(v[1]))[:limit]
            ans=join(selected,False,30000,states=3);runs[family+str(limit)]=ans
            print(visible,family,limit,ans['status'],flush=True)
            if ans['status'] is True:
                tags=ans['witness'];words=[w for n in selected for tag,ws in selected[n] if tag==tags[n]['source'] for w in ws]
                assert minimum(words)==3
                break
        out[str(visible)]=runs
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='Raw1 full word-aligned panels, shared three prefix maps, free word states incl panel starts; shortlist sizes only for finding positive witnesses. Every positive relabeled and checked by direct group replay and exact minimum.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
