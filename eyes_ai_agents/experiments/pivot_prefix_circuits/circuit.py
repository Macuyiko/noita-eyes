"""Append-only exact physical prefixes, sharing a static pair chart."""


class Circuit:
    def __init__(self,m,rows,windows,initial=None):
        self.m=m;self.n=m['n'];self.rows=rows;self.windows=windows;self.top=m['top']
        self.clauses=[];self.true=self.var();self.clauses.append([self.true]);self.events=[]
        head=list(range(self.n)) if initial is None else initial
        start=[[self.true if head[i]==x else -self.true for x in range(self.n)] for i in range(self.n)]
        self.heads=[[start] for _ in rows];self.steps=[[] for _ in rows];self.links=set()

    def var(self):self.top+=1;return self.top

    def add(self,clause):
        # Simplify ONLY the known constant; do not silently simplify variables.
        if self.true in clause:return
        clause=list(dict.fromkeys(x for x in clause if x!=-self.true))
        if any(-x in clause for x in clause):return
        self.clauses.append(clause)

    def eq(self,a,b,guard):
        self.add([-guard,-a,b]);self.add([-guard,a,-b])

    def conjunction(self,a,b):
        z=self.var();self.add([-z,a]);self.add([-z,b]);self.add([z,-a,-b]);return z

    def disjunction(self,a,b):
        z=self.var();self.add([-a,z]);self.add([-b,z]);self.add([a,b,-z]);return z

    def step(self,p):
        t=len(self.steps[p]);c=self.rows[p][t];old=self.heads[p][-1];n=self.n;normal=self.m['normal'][c]
        selected=[self.var() for _ in range(n)]
        for i in range(n):
            for x in range(n):self.eq(selected[i],self.m['bits'][c][x],old[i][x])
        self.add([-selected[0]])
        prefix=-self.true;lows=[];highs=[];prefixes=[]
        for i in range(1,n):
            lows.append(self.conjunction(selected[i],-prefix));highs.append(self.conjunction(selected[i],prefix))
            prefix=self.disjunction(prefix,selected[i]);prefixes.append(prefix)
        lowcard=[self.var() for _ in range(n)];highcard=[self.var() for _ in range(n)]
        for x in range(n):
            self.add([-lowcard[x],normal]);self.add([-highcard[x],normal])
            for i in range(1,n):
                self.eq(lowcard[x],old[i][x],lows[i-1]);self.eq(highcard[x],old[i][x],highs[i-1])
        new=[[self.var() for _ in range(n)] for _ in range(n)]
        for x in range(n):
            self.eq(new[0][x],lowcard[x],normal);self.eq(new[0][x],old[0][x],-normal)
            for i in range(1,n):
                self.eq(new[i][x],highcard[x],lows[i-1]);self.eq(new[i][x],old[0][x],highs[i-1])
                self.eq(new[i][x],old[i][x],-selected[i])
        spec=dict(panel=p,time=t,eye=c,selected=selected,lows=lows,highs=highs,prefixes=prefixes,
                  lowcard=lowcard,highcard=highcard,head=new)
        self.steps[p].append(spec);self.heads[p].append(new);self.events.append(dict(kind='step',spec=spec))

    def extend(self,depths):
        begin=len(self.clauses);eventbegin=len(self.events)
        for p,depth in enumerate(depths):
            assert len(self.steps[p])<=depth<=len(self.rows[p])
            while len(self.steps[p])<depth:self.step(p)
        for j,(a,s,b,t,l) in enumerate(self.windows):
            for k in range(l):
                if (j,k) in self.links:continue
                if s+k<len(self.steps[a]) and t+k<len(self.steps[b]):
                    left=self.steps[a][s+k]['selected'];right=self.steps[b][t+k]['selected']
                    for x,y in zip(left,right):self.eq(x,y,self.true)
                    self.links.add((j,k));self.events.append(dict(kind='link',window=j,offset=k))
        return self.clauses[begin:],self.events[eventbegin:]

    def depths(self):return [len(x) for x in self.steps]

    def assignment(self,basevalues,chart):
        import itertools
        values=list(basevalues)+[False]*(self.top+1-len(basevalues));values[self.true]=True
        pairs=list(itertools.combinations(range(self.n),2))
        for p,steps in enumerate(self.steps):
            for spec in steps:
                old=self.heads[p][spec['time']];head=[next(x for x,v in enumerate(row) if values[abs(v)]==(v>0)) for row in old]
                slot=chart[spec['eye']];isnormal=slot<len(pairs)
                sel=[int(isnormal and x in pairs[slot]) for x in head]
                assert not sel[0]
                positions=[i for i in range(1,self.n) if sel[i]];assert len(positions)==(2 if isnormal else 0)
                for v,flag in zip(spec['selected'],sel):values[v]=bool(flag)
                prefix=False
                for i in range(1,self.n):
                    values[spec['lows'][i-1]]=bool(sel[i] and not prefix)
                    values[spec['highs'][i-1]]=bool(sel[i] and prefix)
                    prefix|=bool(sel[i]);values[spec['prefixes'][i-1]]=prefix
                low=head[positions[0]] if positions else None;high=head[positions[1]] if positions else None
                for x in range(self.n):values[spec['lowcard'][x]]=x==low;values[spec['highcard'][x]]=x==high
                if positions:
                    i,j=positions;head[0],head[i],head[j]=head[i],head[j],head[0]
                for i,row in enumerate(spec['head']):
                    for x,v in enumerate(row):values[v]=head[i]==x
        return values
