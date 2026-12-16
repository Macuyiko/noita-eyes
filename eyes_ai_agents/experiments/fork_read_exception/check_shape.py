from check import *
import array,gzip


def main():
    mod=module('shape');j=json.loads((D/'shape.json').read_bytes());assert all(parent.H((D.parents[1]/k).read_bytes())==h for k,h in j['hashes'].items());report={};remaining={}
    for name,op,rs,lf,ins,rt,truth in mod.data():
        rec=j['cases'][name];checked=[]
        for ph in rec['phases']:
            st=gzip.decompress((D/f'shape_{name}_{ph["cap"]}.gz').read_bytes());assert parent.H(st)==ph['status_sha'] and [st.count(i) for i in range(4)]==ph['stats'][:4]
            for w in ph['keys']:
                x,y=check_witness(w,op,rs,lf,ins,rt,rt[0]);assert all((a==0)==(b==0) for a,b in zip(x,y)) and w['differences']==[i for i,(a,b) in enumerate(zip(x,y)) if a!=b];checked.append(len(w['differences']))
        report[name]=dict(replayed_differences=checked,starting=rec['starting_masks'],statuses=[ph['stats'][:4] for ph in rec['phases']]);
        if truth:assert checked;continue
        phdir=mod.PH;base=json.loads((phdir/'result.json').read_bytes())['cases'][name]['phases']|json.loads((phdir/'opening_result.json').read_bytes())['cases'][name]['phases'];masks=list(array.array('I',gzip.decompress((mod.B/'candidate_masks.u32.gz').read_bytes())));q={m:1 for m in masks}
        for label in ('prefix8','left','right','right_deep','opening','opening_deep'):
            deep=label.endswith('_deep');g=sorted(m for m,v in q.items() if v>=(2 if deep else 1));parent.random.Random(118895).shuffle(g);st=gzip.decompress((phdir/f'{name}_{label}.z').read_bytes());assert parent.H(array.array('I',g).tobytes())==base[label]['group_hash'] and parent.H(st)==base[label]['status_sha'];n=dict(zip(g,st));q.update(n) if deep else None
            if not deep:q=n
        g=[m for m,v in q.items() if v]
        for ph in rec['phases']:
            g.sort();parent.random.Random(118976).shuffle(g);st=gzip.decompress((D/f'shape_{name}_{ph["cap"]}.gz').read_bytes());assert parent.H(array.array('I',g).tobytes())==ph['group_sha'] and len(st)==len(g);g=[m for m,v in zip(g,st) if v!=0]
        remaining[name]=sorted(g)
    assert remaining['Eyes']==remaining['rename'];buf=array.array('I',remaining['Eyes']).tobytes();(D/'shape_survivors.u32.gz').write_bytes(gzip.compress(buf,mtime=0));(D/'shape_audit.json').write_text(json.dumps(dict(cases=report,remaining=len(buf)//4,remaining_sha=parent.H(buf),shape_sha=parent.H((D/'shape.json').read_bytes()),code_sha=parent.H(Path(__file__).read_bytes())),indent=1));print('Remaining private histories:',len(buf)//4)

if __name__=='__main__':main()
