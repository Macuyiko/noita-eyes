import itertools,json,random
from pathlib import Path
from hashlib import sha256
from affine_master_two_cut_obstruction import eliminate,bounded_residue

def masks(ds,n=83):
    items=sorted(ds);all_masks={}
    for k in range(1,n):
        inv=pow(k,-1,n)
        for mask in range(1<<len(items)):
            if mask in all_masks:continue
            kept=[i for p,i in enumerate(items) if mask>>p&1]
            if all(min((inv*(ds[j]-ds[i]))%n,(inv*(ds[i]-ds[j]))%n)<=j-i for i,j in itertools.combinations(kept,2)):
                all_masks[mask]=k
    largest=max(k.bit_count() for k in all_masks)
    return largest,[(tuple(i for j,i in enumerate(items) if m>>j&1),k) for m,k in all_masks.items() if m.bit_count()==largest]

def control():
    rng=random.Random(20292);out=[]
    n=83;master=rng.sample(range(n),n);x={c:i for i,c in enumerate(master)}
    for a,b,ordinary,special in [(76,4,1,6),(8,73,3,0),(1,9,7,10),(21,33,78,11)]:
        ar=rng.sample(range(n),50);trigger=set(ar[::3])
        advance=lambda h:special if h in trigger else ordinary
        # The same two-step rule is used in each panel. Both cuts occur often.
        word=rng.choices(ar,k=66);extra=next(h for h in ar if advance(h)!=0);s=advance(extra)
        root=[None]*n
        for c,h in x.items():root[(a*h+b)%n]=c
        def enc(word,deck,phase):
            ct=[]
            for h in word:ct.append(deck[(h-phase)%n]);phase+=advance(h)
            return ct
        phase_e,phase_w=7,13
        e=enc(word,master,phase_e);w=enc(word[:33]+[extra]+word[33:],root,phase_w)
        pairs=[(w[t+(t>=33)],e[t],int(t>=33)) for t in range(66)]
        beta=(b+phase_w-phase_e)*pow(s,-1,n)%n
        shift=0 if a==1 else beta*pow(a-1,-1,n)%n
        y={c:(v*pow(s,-1,n)+shift)%n for c,v in x.items()}
        beta=(beta+(1-a)*shift)%n
        assert all(y[q]==(a*y[p]+beta+z)%n for p,q,z in pairs)
        status,fixed=eliminate(pairs,a,n)
        assert status=='open' and all(y[c]==v for c,v in fixed.items())
        e2word=rng.choices(ar,k=35);e2word+=e2word[:32]
        stride,offset=9,18;deck=[None]*n
        for c,v in y.items():deck[(stride*v+offset)%n]=c
        ct=enc(e2word,deck,23)
        ds={i:(y[ct[i+35]]-y[ct[i]])%n for i in range(32)}
        k=(ordinary-special)*pow(stride,-1,n)%n
        for i,j in itertools.combinations(ds,2):
            assert bounded_residue((ds[j]-ds[i])*pow(k,-1,n))<=j-i
        out.append(dict(slope=a,cuts=[ordinary,special],insert=s,changes=sum(v in trigger for v in word),key_sha=sha256(bytes(master+root+deck)).hexdigest()))
    return out

if __name__=='__main__':
    here=Path(__file__).parent
    files=[here/'affine_master_two_cut_obstruction.json',here/'affine_master_two_cut_obstruction.py',Path(__file__)]
    ds={int(i):v for i,v in json.loads(files[0].read_bytes())['e2_differences'].items()}
    top,sols=masks(ds)
    assert top==5
    print(top,sols)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(maximum_in_sliding_count_relaxation=top,possibilities=sols,controls=control(),coords='Eight E2 raw start positions with fixed coordinates for both labels; each compared with raw +35. Check all 256 tie subsets and 82 count multipliers. Actual binary schedule or physical plaintext need not attain a surviving subset. Variable-cut physical controls include nontrivial cuts on both West flanks.',hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
