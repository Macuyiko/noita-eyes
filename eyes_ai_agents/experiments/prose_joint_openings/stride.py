from run import HERE,prev,H,AL,json,os,tempfile,Path,subprocess,re,random
import math
from collections import Counter

CL=[(w,s) for w in (27,37) for s in range(w,42)]+[(0,1),(0,2)]

def key(r,cl,sign):
    w,s=CL[cl];bg=not w;w=w or r.choice((27,37));heads=r.sample(range(w),27)
    while True:
        g=r.sample(range(83),83)
        if g.index(heads[0])>=w:break
    ops=[g]
    if bg:
        for j in range(1 if cl==20 else 26):
            outside=r.sample(range(w,83),w);other=sorted(set(range(83))-set(outside));r.shuffle(other);ops.append(outside+other)
    return heads,s if sign else 83-s,ops

def encrypt(chars,k):
    heads,s,ops=k;d=list(range(83));out=[]
    for c in chars:
        x=AL.index(c);out.append(d[heads[x]])
        if x and len(ops)==1:d=d[s:]+d[:s]
        else:d=[d[j] for j in ops[0 if not x else 1 if len(ops)==2 else x]]
    return out

def hist(rows):
    counts=[0]*25
    for row in rows:
        last={}
        for i,c in enumerate(row):
            d=i-last.get(c,-100);last[c]=i
            if i>=26:counts[d if d<=24 else 0]+=1
    return counts

def mix(xs):
    m=max(xs);return m+math.log(sum(math.exp(x-m) for x in xs)/len(xs))

def main():
    raw,h,g,_=[f.read_bytes() for f in prev.FILES];co=json.loads(raw);eyes=[co['full'][k][1:] for k in co['names']];ns=list(map(len,eyes));assert sum(ns)==1027;book=h.decode().strip();text=' '.join(re.findall('[a-z]+',re.split(r'(?m)^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG EBOOK.*$',g.decode('utf-8-sig'))[1].lower()));spec=[];audit={};r=random.Random(118900)
    for c in range(22):
        for j in range(24):
            k=key(r,c,j%2);hs,s,ops=k;o=r.randrange(len(book)-20000+1);spec.append(' '.join(map(str,[c,s,o,20000,len(ops),*hs,*(x for p in ops for x in p)])))
            if j==0:audit[len(spec)-1]=hist([encrypt(book[o:o+20000],k)])
    blobs='\n'.join(spec)
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as t:
        d=Path(t);(d/'book').write_text(book);(d/'models').write_text(blobs);(d/'s.cpp').write_bytes((HERE/'stride.cpp').read_bytes())
        def call(exe,*args):subprocess.run(['docker','run','--rm','--cpus=2','--mount',f'type=bind,source={t},target=/w','-w','/w','--entrypoint',exe,prev.IMAGE,*map(str,args)],check=True,timeout=130)
        call('g++','-O3','-std=c++17','s.cpp','-o','s');call('timeout',120,'./s');lines=(d/'hist').read_text().splitlines();assert len(lines)==528;HIST=[[1]*25 for _ in CL]
        for i,line in enumerate(lines):
            c,*v=map(int,line.split());assert c==i//24 and sum(v)==19974 and v[1]==0 and (i not in audit or audit[i]==v);HIST[c]=[x+y for x,y in zip(HIST[c],v)]
    lp=[[math.log(x/sum(v)) for x in v] for v in HIST]
    def evaluate(rows):
        assert [len(r) for r in rows]==ns
        ss=[]
        for seg in (rows[:7],rows[7:]):
            cnt=hist(seg);ss.append([sum(a*b for a,b in zip(cnt,p)) for p in lp]);
            # independent return enumeration, no last-occurrence table
            if not recs:
                every=[next((j for j in range(1,25) if row[i-j]==row[i]),0) for row in seg for i in range(26,len(row))];assert all(abs(v-sum(p[q] for q in every))<1e-7 for v,p in zip(ss[-1],lp))
        tr,rs=ss;order=sorted(range(20),key=lambda i:-tr[i]);w=order[0];ratio=[mix(q[:20])-mix(q[20:]) for q in ss];return dict(winner=w,scores=ss,ratio=ratio,strong=(tr[w]-max(tr[order[1]],*tr[20:])>=3 and rs[w]>max(rs[20:])),family=(ratio[0]>=3 and ratio[1]>0))
    recs=[]
    for c in range(22):
        for j in range(16 if c<20 else 64):
            seed=119000+c*100+j;r=random.Random(seed);k=key(r,c,j%2);starts=[text.index(' ',r.randrange(len(text)//10,len(text)*9//10))+1 for _ in ns];p=[list(text[o:o+n]) for o,n in zip(starts,ns)]
            for i in range(1,9):p[i][:2]=p[0][:2]
            for i in (1,2):p[i][:24]=p[0][:24]
            for i in (4,5,6,7,8):p[i][:5]=p[3][:5]
            for i in (6,7,8):p[i][:9]=p[4][:9]
            for i in (7,8):p[i][:20]=p[6][:20]
            rows=[encrypt(row,k) for row in p];assert not any(x==y for row in rows for x,y in zip(row,row[1:]));rec=evaluate(rows);rec.update(seed=seed,true=c,key_sha=H(bytes([*k[0],k[1],*(v for op in k[2] for v in op)])),cipher_sha=H(b''.join(map(bytes,rows))));recs.append(rec)
    pos,neg=recs[:320],recs[320:];per=[sum(x['winner']==c for x in pos if x['true']==c) for c in range(20)];nfalse=sum(x['strong'] for x in neg);fpos=sum(x['family'] for x in pos);fneg=sum(x['family'] for x in neg);cg=sum(per)>=160 and min(per)>=6 and nfalse<=6;fg=fpos>=208 and fneg<=6
    targets=[];controls=HERE.parent/'short_lag_resync_audit/controls.json'
    if cg or fg:
        for rows in [eyes]+[[z['full'][k][1:] for k in co['names']] for z in json.loads(controls.read_bytes())]:targets.append(evaluate(rows))
    result=dict(hashes={str(p.relative_to(prev.ROOT)):H(p.read_bytes()) for p in [HERE/'stride.cpp',HERE/'stride.py',HERE/'STRIDE_PLAN.md',controls,*prev.FILES[:3]]},training_specs=H(blobs.encode()),classes=CL,histograms=HIST,recovery=per,stride=sum(CL[x['winner']][1]==CL[x['true']][1] for x in pos),width=sum(CL[x['winner']][0]==CL[x['true']][0] for x in pos),strong_false=nfalse,family_pos=fpos,family_neg=fneg,class_gate=cg,family_gate=fg,controls=recs,target_and_controls=targets);(HERE/'stride.json').write_text(json.dumps(result,separators=(',',':')));print(per,sum(per),'stride',result['stride'],'width',result['width'],'false',nfalse,'family',fpos,fneg,'gates',cg,fg,'target',targets[0] if targets else None,flush=True)

if __name__=='__main__':main()
