"""Replay all joint witnesses from their stored raw-1 decks, with a label-position codec."""
from opening import *


def body(initial,ct):
    ai=[A.index(i) for i in range(83)];gi=[G.index(i) for i in range(83)];pos=[initial.index(c) for c in range(83)];heads=[]
    for x in ct:
        v=pos[x];assert v<37;heads.append(v);mapping=ai if v else gi;pos=[mapping[s] for s in pos]
    return heads

def main():
    j=json.loads((D/'joint.json').read_bytes());k=json.loads((D/'look.json').read_bytes());o=json.loads((D/'opening_result.json').read_bytes());p=json.loads(FILE.read_bytes())['full'];rho=random.Random(118890).sample(range(83),83);summ={}
    for name,rs,ls,ins,post,truth,deck in cases():
        op=o['cases'][name]['opening'];target=p['W4'][68:101];target=[rho[c] for c in target] if name=='rename' else target
        if deck:
            wp=decode(decode(deck,rs[0])[0],ls[0]+[ins])[0];ep=decode(decode(deck,rs[1])[0],ls[1])[0];target=emit(wp,decode(ep,post)[1])
        summ[name]={}
        for family,data in [('joint',j),('look',k)]:
            for key,rec in data['cases'][name].items():
                if '/' not in key:continue
                n,cap=map(int,key.split('/'));st=gzip.decompress((D/f'{family}_{name}_{n}_{cap}.z').read_bytes());assert H(st)==rec['status_sha'] and [st.count(i) for i in range(4)]==rec['report'][:4]
                casesout=[]
                for w in rec['witnesses']:
                    ini=w['initial'];assert sorted(ini)==list(range(83));a=body(ini,op+rs[0]+ls[0]+[ins]+w['completion']);b=body(ini,op+rs[1]+ls[1]+post);assert a[:20]==b[:20] and a[33:66]==b[32:65] and a[67:]==b[65:] and w['completion'][:n]==target[:n]
                    assert [sum((v==0)<<i for i,v in enumerate(seq)) for seq in (a[20:33],b[20:32])]==[w['mask']>>12,w['mask']&4095];casesout.append(dict(mask=w['mask'],first_failure_raw=next((68+i for i,(v,y) in enumerate(zip(w['completion'],target)) if v!=y),None)))
                summ[name][f'{family}_{key}']=dict(status=rec['report'][:4],replays=casesout)
    files=['joint.py','joint.inc','joint.json','look.py','look.inc','look.json','projection_audit.json','look_audit.json','JOINT_PLAN.md','LOOK_PLAN.md','partners.py','partners.json','check_joint.py'];(D/'joint_audit.json').write_text(json.dumps(dict(summary=summ,hashes={f:H((D/f).read_bytes()) for f in files}),indent=1));print('Joint forecast and physical replay audit passed')

if __name__=='__main__':main()
