from run import *


def main():
    q=json.loads((D/'boundary.json').read_bytes());sets={i[0]:i for i in datasets()};lo,hi=4,33;out=[]
    for step in q['steps']:
        k=step['k'];row={};assert lo<k<hi
        for name,r in step['cases'].items():
            _,op,rs,lf,ins,rt,ids,truth=sets[name];data=' '.join(map(str,op+sum(rs,[])+sum(lf,[])+[ins]+rt[0][:k]+rt[1]));assert H(data.encode())==r['input'];buf=gzip.decompress((D/f'{name}_boundary{k}.gz').read_bytes());assert H(buf)==r['sha'];rows=[list(map(int,l.split())) for l in buf.splitlines()];assert len(rows)==r['arms'][0] and [sum(l[i] for l in rows) for i in range(1,9)]==r['totals'];assert r['skipped']==r['arms'][0]*r['arms'][1]-r['totals'][0];assert r['status']==('SAT' if r['witnesses'] else 'NO' if r['skipped']==0 and r['totals'][-2:]==[0,0] else 'UNKNOWN');assert not truth or r['status']!='NO'
            for w in r['witnesses']:
                z=w['mode'];hsW,pos=decode(inv(w['initial']),op+rs[0]+lf[0]+[ins]+w['right']);hsE,_=decode(inv(w['initial']),op+rs[1]+lf[1]+rt[1]);assert hsW[:20]==hsE[:20] and hsW[33:66]==hsE[32:65] and hsW[67:]==hsE[65:] and (hsW[66]==0)==z;assert w['right'][:k]==rt[0][:k] and w['first_mismatch']==next((68+i for i,(a,b) in enumerate(zip(w['right'],rt[0])) if a!=b),None)
            row[name]=r['status']
        assert {'SAT','NO'}!={row['Eyes'],row['rename']};out.append((k,row));s=row['Eyes'];lo=k if s=='SAT' else lo;hi=k if s=='NO' else hi
    assert [lo,hi]==q['bracket'];(D/'boundary_audit.json').write_text(json.dumps(dict(bracket=[lo,hi],steps=out,input_sha=H((D/'boundary.json').read_bytes()),checker_sha=H(Path(__file__).read_bytes())),indent=1));print('Verified boundary:',lo,hi)

if __name__=='__main__':main()
