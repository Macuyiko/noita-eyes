"""Enumerate legal three-read paperclip motions after the first discrepant read."""
from collections import Counter
import hashlib
import json
from pathlib import Path

def read(n,origin,previous,h):
    ring=[(origin+i)%n for i in range(n)]
    ring.remove(previous)
    return ring[h]

def sign(a,b,n):
    d=(b-a)%n
    assert d in (0,1,n-1)
    return -1 if d==n-1 else d

def main():
    report={}
    for n in range(3,10):
        counts=Counter()
        for h0 in range(n-1):
            for a0,b0 in [(h0,h0+1),(h0+1,h0)]:
                e0=sign(a0,b0,n)
                for s0 in range(n):
                    for h1 in range(n-1):
                        a1=read(n,s0,a0,h1);b1=read(n,s0,b0,h1)
                        e1=sign(a1,b1,n)
                        if e1==-e0:assert (a1-a0)%n==e0%n
                        for s1 in range(n):
                            for h2 in range(n-1):
                                o=(s0+s1)%n
                                a2=read(n,o,a1,h2);b2=read(n,o,b1,h2)
                                e2=sign(a2,b2,n)
                                if e1==0:assert e2==0
                                if e1 and e2==-e1:assert (a2-a1)%n==e1%n
                                if e0==e1==e2:
                                    assert (a1-a0)%n==s1
                                    counts['same_sign_triple']+=1
                                counts['paths']+=1
        report[n]=counts
    p=Path(__file__)
    p.with_suffix('.json').write_text(json.dumps(dict(results=report,code_sha256=hashlib.sha256(p.read_bytes()).hexdigest()),indent=1))
    print(sum(x['paths'] for x in report.values()),sum(x['same_sign_triple'] for x in report.values()))
if __name__=='__main__':main()
