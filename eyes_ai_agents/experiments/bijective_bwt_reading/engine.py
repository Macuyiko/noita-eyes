from functools import cmp_to_key
import collections

def factors(text):
    text=tuple(text);out=[];i=0;n=len(text)
    while i<n:
        j=i+1;k=i
        while j<n and text[k]<=text[j]:
            k=i if text[k]<text[j] else k+1;j+=1
        size=j-k
        while i<=k:out.append(text[i:i+size]);i+=size
    return out

def forward(text):
    rotations=[]
    for factor in factors(text):
        rotations.extend(factor[i:]+factor[:i] for i in range(len(factor)))
    def compare(a,b):
        x=a+b;y=b+a
        return (x>y)-(x<y)
    rotations.sort(key=cmp_to_key(compare))
    return [word[-1] for word in rotations]

def inverse(last):
    counts=collections.Counter(last);before={};at=0
    for v in sorted(counts):before[v]=at;at+=counts[v]
    seen=collections.Counter();lf=[]
    for v in last:lf.append(before[v]+seen[v]);seen[v]+=1
    visited=set();backward=[];lengths=[]
    for start in range(len(last)):
        if start in visited:continue
        at=start;size=0
        while at not in visited:
            visited.add(at);backward.append(last[at]);size+=1;at=lf[at]
        assert at==start;lengths.append(size)
    return list(reversed(backward)),lengths
