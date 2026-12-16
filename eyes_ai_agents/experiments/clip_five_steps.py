from clip_path import *
A=Path(__file__)
def turns():
    return sorted({bytes(sorted((a+b*i)%83 for i in range(5))) for a in range(83) for b in range(1,83)})
if __name__=='__main__':
    rows=json.loads(C.read_bytes())['full']
    src=b''.join(turns());print(len(src)//5)
    out={};rest=bytearray()
    for p in [2]+shapes():
        out[p],left=stage(rows,src,5,p,[3000,60000])
        for i in range(0,len(left),5):rest.extend(bytes([p])+left[i:i+5])
        A.with_suffix('.json').write_text(json.dumps(out))
        A.with_suffix('.bin').write_bytes(rest)
