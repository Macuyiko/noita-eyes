from partition import HERE,CORPUS,CHART,one,physical,local,json,subprocess
def batch(binary,lines,tag):
    path=HERE/(tag+'_input');path.write_text('\n'.join(lines)+'\n')
    cmd=['docker','run','--rm','--cpus=12','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
         'cd /tmp && split -n r/24 /case/'+path.name+' job && ls job* | xargs -P12 -I@ sh -c "/case/'+binary+' < @ > out@" && cat outjob*']
    out=subprocess.run(cmd,text=True,capture_output=True,check=True)
    answers=[list(map(int,line.split())) for line in out.stdout.splitlines()]
    assert len(answers)==len(lines)
    return answers
def base(k,seed,z,x,steps):
    gs=json.loads((HERE/('packing%d.json'%k)).read_bytes());chart=[]
    for us in gs:chart.extend([len(us),*local(z,us)])
    return gs,[len(x),len(gs),seed,steps],chart
def pinword(z,us,indices,ct,pins):
    d=list(range(83));mapping={};inv={};word=[]
    def walk(j):
        if j==len(indices):return True
        i=indices[j];c=ct[i]
        for u in ([pins[i]] if i in pins else us):
            h=2*u+1;t=h+1;s=z[u];v=d[h]
            if mapping.get(v,c)!=c or inv.get(c,v)!=v:continue
            fresh=v not in mapping;mapping[v]=c;inv[c]=v
            d[h],d[t],d[s]=d[s],d[h],d[t];word.append(u)
            if walk(j+1):return True
            d[h],d[t],d[s]=d[t],d[s],d[h];word.pop()
            if fresh:del mapping[v];del inv[c]
        return False
    assert walk(0)
    return word,mapping

def assemble(z,ct,gs,owner,pins):
    labels={};word=[None]*len(ct)
    for g,us in enumerate(gs):
        idx=[i for i,c in enumerate(ct) if owner[c]==g]
        w,m=pinword(z,us,idx,ct,pins)
        for i,u in zip(idx,w):word[i]=u
        labels.update(m)
    labels.update(zip(sorted(set(range(83))-labels.keys()),sorted(set(range(83))-set(ct)),strict=True))
    deck=[labels[i] for i in range(83)]
    assert physical(z,word,deck)==ct
    return dict(word=word,deck=deck)
def main():
    rows=json.loads(CORPUS.read_bytes())['full'];z=json.loads(CHART.read_bytes())['recipe']
    tasks=[];info={};seq=0;anchors={};records={}
    for k in [4,5,6]:
        for seed in range(16):
            seq+=1;gs,fields,chart=base(k,seq,z,rows['E4'],40000)
            tasks.append(' '.join(map(str,fields+rows['E4']+chart)));info[seq]=(k,gs)
    for seed,energy,*p in batch('partition',tasks,'references'):
        if energy:continue
        k,gs=info[seed];reference=assemble(z,rows['E4'],gs,dict(zip(p[::2],p[1::2])),{})
        anchors[seed]=dict(k=k,**reference)
    tasks=[];info={};seq=0
    for seed,rec in sorted(anchors.items()):
        for name,src,a,n in [('E5',59,60,31),('W4',70,73,32),('control',59,59,31)]:
            if name=='control' and seed!=min(anchors):continue
            ct=rows[name if name!='control' else 'E4']
            for rep in range(3):
                seq+=1;gs,fields,chart=base(rec['k'],seq,z,ct,30000)
                which={u:(g,us.index(u)) for g,us in enumerate(gs) for u in us}
                pins=dict(zip(range(a,a+n),rec['word'][src:src+n]))
                anchor=[v for u in pins.values() for v in which[u]]
                tasks.append(' '.join(map(str,fields+[a,a+n]+ct+chart+anchor)))
                info[seq]=seed,name,gs,pins,ct
    wins={}
    for i,energy,*p in batch('pinned',tasks,'tied'):
        seed,name,gs,pins,ct=info[i];key=str(seed)+'_'+name
        records[key]=min(energy,records.get(key,10000))
        if not energy and key not in wins:
            r=assemble(z,ct,gs,dict(zip(p[::2],p[1::2])),pins)
            assert all(r['word'][i]==u for i,u in pins.items())
            wins[key]=r
    (HERE/'ties.json').write_text(json.dumps(dict(anchors=anchors,records=records,wins=wins),indent=2))
    print('anchors',len(anchors),'wins',list(wins),'minima',{n:min(v for k,v in records.items() if k.endswith(n)) for n in ['E5','W4','control']})
if __name__=='__main__':main()
