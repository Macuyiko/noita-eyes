from seed_links import *
# Propagate initial slots minus b. From A to B add 5, to C invert P, to D apply G.
seen={25}
out=[]
for i in [33,53]:
    a,b,c,y=data[i]
    seen.add(y)
out=['int r25=x,r77=g[x],r3=m(x+5);','mask U=bit(x)|bit(r77)|bit(r3);if(r77==x||r77==r3)return false;']
edges=list(dict.fromkeys((a,z,k) for a,b,c,y in data.values() for k,z in enumerate([b,c,y])))
for edge in [(25,77,2),(77,3,2),(25,3,0)]:edges.remove(edge)
while True:
    for a,z,k in sorted(edges,key=lambda t: -sum(y in seen for y in t[:2])):
        if a in seen or z in seen:break
    else:break
    edges.remove((a,z,k))
    if a in seen:
        expr=[f'm(r{a}+5)',f'm(q[m(m(r{a}+d)+29)]-d)',f'g[r{a}]'][k]
    else:
        expr=[f'm(r{z}-5)',f'm(m(p[m(r{z}+d)]-29)-d)',f'm(p[r{z}]-39)'][k]
        a,z=z,a
    if z in seen:out.append(f'if(r{z}!={expr})return false;')
    else:
        out.append(f'int r{z}={expr};if(U&bit(r{z}))return false;U|=bit(r{z});')
        seen.add(z)
assert len(seen)==55 and len(edges)==3
Path(__file__).with_suffix('.inc').write_text('\n'.join(out)+'\n')
