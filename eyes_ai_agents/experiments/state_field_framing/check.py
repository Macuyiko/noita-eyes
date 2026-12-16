"""Finite physical framing audit; no legacy codec, engine or fitting imports."""
import hashlib,itertools,json,random
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def physical(C,slots):
    deck=list(C);out=[C[0]]
    for r in slots:
        if r==0:raise ValueError('TOP_SELECTOR')
        out.append(deck[r]);deck[0],deck[r]=deck[r],deck[0]
    return out
def inverse(row,C):
    deck=list(C);assert deck[0]==row[1];codes=[];slots=[]
    for c in row[2:]:
        r=deck.index(c)
        if r==0:raise ValueError('TOP_OUTPUT')
        slots.append(r);codes.append(C[r]);deck[0],deck[r]=deck[r],deck[0]
    return codes,slots
def normalized(stream,n):
    # Card -> INITIAL slot label. Independent of physical deck order.
    labels=list(range(n));u=stream[0];top=u;out=[]
    for c in stream[1:]:
        if c==top:raise ValueError('REPEAT')
        x=labels[c];out.append(x);labels[top]=x;labels[c]=u;top=c
    return out
def old_physical(row,C):
    deck=list(C);h=row[0];r=deck.index(h);deck[0],deck[r]=deck[r],deck[0];codes=[]
    for c in row[1:]:
        r=deck.index(c)
        if r==0:raise ValueError('TOP_OUTPUT')
        codes.append(C[r]);deck[0],deck[r]=deck[r],deck[0]
    return codes
def pattern(row):
    seen={};return [seen.setdefault(c,len(seen)) for c in row]
def main():
    assert not (P/'audit.json').exists()
    roll=hashlib.sha256();words=cells=equiv=edge=0
    for n in range(2,6):
        for C in itertools.permutations(range(n)):
            u=C[0]
            for h in range(n):
                for rs in itertools.product(range(1,n),repeat=4):
                    row=[h]+physical(C,rs);want=[C[r] for r in rs]
                    codes,got=inverse(row,C);assert codes==want and got==list(rs)
                    assert normalized(row[1:],n)==want and u not in want
                    assert [h]+physical(C,got)==row
                    if h!=u:
                        old=old_physical(row,C);base=normalized(row,n)
                        conditional=[h if b==u else b for b in base]
                        assert old==conditional==[h]+want;equiv+=1
                    else:
                        try:old_physical(row,C);raise AssertionError('edge accepted')
                        except ValueError:pass
                        edge+=1
                    roll.update((json.dumps([n,list(C),h,list(rs),row,codes],separators=(',',':'))+'\n').encode());words+=1;cells+=4
    assert (words,cells)==(161668,646672) and equiv+edge==words
    corpus=ROOT/'data/corpus.json';maskpath=ROOT/'results/conditional_gap.json'
    oldpath=ROOT/'experiments/fixed_top_iv/inputs.json'
    assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert sha(maskpath)=='45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'
    assert sha(oldpath)=='908250d37afa8acd8155a513688f2ecea29916a14611acce4b23f506053eec51'
    raw=json.loads(corpus.read_text())['full'];names=list(raw);rows=list(raw.values());lengths=list(map(len,rows))
    assert sum(lengths)==1036 and {r[1] for r in rows}=={66}
    canonical=[66]+[v for v in range(83) if v!=66]
    actual=[]
    for name,row in raw.items():
        codes,slots=inverse(row,canonical);cut=2*len(row)//3
        assert codes==normalized(row[1:],83) and old_physical(row,canonical)==[row[0]]+codes
        assert inverse(row[:cut],canonical)[0]==codes[:cut-2]
        assert [row[0]]+physical(canonical,slots)==row
        actual.append({'name':name,'metadata':row[0],'state':row[1],'prefix_count':cut-2,'suffix_count':len(row)-cut,'full_carriers':codes,'carriers_sha256':digest(codes)})
    assert sum(x['prefix_count'] for x in actual)==670 and sum(x['suffix_count'] for x in actual)==348
    fixtures=[];knowncells=0
    for j in range(16):
        rng=random.Random(175300+j);C=rng.sample(list(range(83)),83);fixture=[]
        for n in lengths:
            h=rng.randrange(83);rs=[rng.randrange(1,83) for _ in range(n-2)];row=[h]+physical(C,rs);want=[C[r] for r in rs]
            assert inverse(row,C)==(want,rs) and normalized(row[1:],83)==want
            if h!=C[0]:assert old_physical(row,C)==[h]+want
            fixture.append({'raw':row,'slots':rs,'carriers':want});knowncells+=len(want)
        fixtures.append({'seed':175300+j,'C':C,'panels':fixture})
    masks=json.loads(maskpath.read_text())['mask_fixed_indices'];controls=[]
    source=json.loads(oldpath.read_text());assert len(source['controls'])==16
    for control in source['controls']:
        assert control['admitted'];out=control['rows'];checks=0
        for m,(name,row,new) in enumerate(zip(names,rows,out)):
            assert len(row)==len(new) and new[:2]==row[:2]
            cut=2*len(row)//3;codes=actual[m]['full_carriers'];other=inverse(new,canonical)[0]
            assert other==normalized(new[1:],83) and old_physical(new,canonical)==[row[0]]+other
            assert pattern(new)==pattern(row) and all(a!=b for a,b in zip(new,new[1:]))
            for part in (slice(0,cut),slice(cut,None)):assert Counter(row[part])==Counter(new[part])
            for part in (slice(0,cut-2),slice(cut-2,None)):assert Counter(codes[part])==Counter(other[part])
            for t in masks[name]:
                assert row[t]==new[t]
                if t>=2:assert codes[t-2]==other[t-2]
            checks+=len(row)
        controls.append({'name':control['name'],'changed_cells':sum(a!=b for row,new in zip(rows,out) for a,b in zip(row,new)),'raw_sha256':digest(out),'raw_cells_checked':checks,'status':'PASS_STATE_FIELD_INVARIANTS'})
    # The first field is retained, but has no cipher effect in THIS model.
    for m,row in enumerate(rows):
        changed=row[:];changed[0]=(changed[0]+1)%83
        assert inverse(changed,canonical)[0]==actual[m]['full_carriers']
    damages=0
    for row in ([0,1,1],[2,1,1]):
        try:inverse(row,[1,0,2]);raise AssertionError('invalid body accepted')
        except ValueError:damages+=1
    assert damages==2
    out={'status':'PASS_STATE_FIELD_FRAMING_MECHANICS','finite_records':words,'true_body_cells':cells,'equivalent_h_ne_u_cases':equiv,'non_equivalent_h_eq_u_cases':edge,'finite_receipt_sha256':roll.hexdigest(),'known_body_cells':knowncells,'fixtures':fixtures,'actual':actual,'controls':controls,'raw_symbols':1036,'metadata_cells':9,'state_cells':9,'body_cells':1018,'prefix_cells':670,'suffix_cells':348,'coordinates':'full[2:floor(2*n/3)); new body b=fullpos-2; continuous state','negative_cases':damages,'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (corpus,maskpath,oldpath,P/'PROTOCOL.md',Path(__file__))},'scope':'Model-conditional mechanics only. No fitting, unknown-key recovery, plaintext, language, cipher identification, family exclusion or solution. N174 controls reused, not independent new replicates.'}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
    print(json.dumps({k:v for k,v in out.items() if k not in ('fixtures','actual','controls','hashes')}))
if __name__=='__main__':main()
