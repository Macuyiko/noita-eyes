from generate import *
def physical(rows,k,tag,setsfile):
    fields=[k,len(rows),*[v for row in rows for v in [len(row),*row]]]
    cmd=['docker','run','--rm','-i','--entrypoint','/case/physical','-v',str(HERE)+':/case','eyes-kissat-proof-n859','/case/'+setsfile]
    with (HERE/(tag+'.fits')).open('w') as f:
        res=subprocess.run(cmd,input=' '.join(map(str,fields)),text=True,stdout=f,stderr=subprocess.PIPE,check=True)
    nums=list(map(int,res.stderr.split()));print(tag,nums,flush=True);return nums
if __name__=='__main__':
    rows=list(json.loads((ROOT/'data/corpus.json').read_bytes())['full'].values())
    results={k:physical(rows,k,'k%d'%k,'k%d.sets'%k) for k in [1,2,3]}
    (HERE/'physical.json').write_text(json.dumps(results))
