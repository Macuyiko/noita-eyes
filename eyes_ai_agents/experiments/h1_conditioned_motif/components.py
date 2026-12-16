from run import ROWS, HERE, json
def largest(edges):
    components=[{i} for i in range(83)]
    for x,y in edges:
        a=next(c for c in components if x in c)
        b=next(c for c in components if y in c)
        if a is not b:
            a.update(b)
            components.remove(b)
    return max(map(len,components))
def measure():
    base=list(zip(ROWS['W1'][29:57],ROWS['E2'][34:62]))+list(zip(ROWS['E4'][68:102],ROWS['W4'][71:105]))
    edges=list(zip(ROWS['E2'][39:71],ROWS['E2'][74:106]))
    sizes=[[largest(base+edges[a:a+k]) for a in range(33-k)] for k in range(33)]
    assert [(k,a,v) for k,row in enumerate(sizes[:8]) for a,v in enumerate(row) if v>48]==[(7,15,49)]
    assert [sizes[k][a] for k,a in [(0,0),(9,6),(23,0),(24,0),(32,0)]]==[23,26,58,58,60]
    (HERE/'components.json').write_text(json.dumps(sizes))
if __name__=='__main__':measure()
