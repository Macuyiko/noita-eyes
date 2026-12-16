from lag_pair import *
def build():
    rows=[r[:] for r in old['key']['rows']]
    rows[45][46],rows[45][76]=rows[45][76],rows[45][46]
    special=[{46:76,76:46}.get(i,i)for i in rows[46]]
    return rows,special
def decode(rows,special):
    out={};hits=[]
    for k,r in D.items():
        d=old['key']['deck'];p=-1;out[k]=[]
        for t,c in enumerate(r):
            h=d.index(c);out[k].append(h)
            if (p,h)==(45,76):hits.append((k,t));m=special
            else:m=rows[h]
            d=[d[i]for i in m];p=h
    return out,hits
def single():
    rows,special=build()
    out,hits=decode(rows,special)
    assert hits==[('W1',33),('E2',38)]
    for k,i,l,j,n in windows.values():assert out[k][i:i+n]==out[l][j:j+n]
    return dict(deck=old['key']['deck'],K=83,rows=rows,special=special,trigger=[45,76])
if __name__=='__main__':
    Path(__file__).with_suffix('.json').write_text(json.dumps(single()))
