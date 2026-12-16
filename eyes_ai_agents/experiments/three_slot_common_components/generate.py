from pathlib import Path
import json,subprocess,itertools
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def generate(rows,alphabet,k,tag):
    fields=[alphabet,k,len(rows)]
    for row in rows:fields.extend([len(row),*row])
    cmd=['docker','run','--rm','-i','--entrypoint','/case/sets','-v',str(HERE)+':/case','eyes-kissat-proof-n859']
    with (HERE/(tag+'.sets')).open('w') as out:
        res=subprocess.run(cmd,input=' '.join(map(str,fields)),stdout=out,stderr=subprocess.PIPE,text=True,check=True)
    counts=list(map(int,res.stderr.split()))
    print(tag,counts,flush=True)
    return counts
if __name__=='__main__':
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036 and len(set(itertools.chain.from_iterable(rows.values())))==83
    out={}
    for k in [1,2,3,4]:
        out[k]=generate(list(rows.values()),83,k,'k%d'%k)
    (HERE/'counts.json').write_text(json.dumps(out))
