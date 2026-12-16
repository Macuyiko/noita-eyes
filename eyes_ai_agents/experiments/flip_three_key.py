from flip_audit import *
from math import prod
p=Path(__file__)
def main():
    e=w|{('H3',28):o['H3',28]}
    doc=json.loads(p.with_name('flip_third.json').read_bytes())
    def choices(k,i):
        return [(k,t) for t in range(max([j for a,j in segments(e) if a==k and j<i]+[0]),i)]
    jobs=[]
    for triple in doc['triples']:
        cuts=list(map(tuple,triple))
        opts=[choices(*cut) for cut in cuts]
        jobs.append((prod(map(len,opts)),cuts,opts))
    count=0;attempts=0;start=time.monotonic()
    for size,cuts,opts in sorted(jobs):
        signs=[(-1)**sum(x==a for x,t in cuts[:i+1]) for i,(a,u) in enumerate(cuts)]
        for events in product(*opts):
            x,y,z=events
            if not x<y<z:continue
            if any((a in events)!=(b in events) for a,b in e.values()):continue
            count+=1
            if time.monotonic()-start>70:
                print(count,attempts,'cap');return
            if not ok(data,e,cuts,signs,events):continue
            attempts+=1
            key=solve(data,e,events)
            if key:
                print(count,attempts,events,key['axis'],key['used'])
                p.with_suffix('.json').write_text(json.dumps(dict(events=events,key=key,key_hash=sha256(json.dumps(key).encode()).hexdigest(),coordinates=doc['coordinates'],hashes=doc['hashes']|{p.name:sha256(p.read_bytes()).hexdigest(),'flip_third.json':sha256(p.with_name('flip_third.json').read_bytes()).hexdigest()}),indent=1))
                return
    print(count,attempts,'end')
if __name__=='__main__':main()
