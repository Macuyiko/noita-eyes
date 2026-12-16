from clip_five_steps_retry import *
T=Path(__file__)
def symmetric():
    return [bytes(sorted((c,(c+a)%83,(c-a)%83,(c+b)%83,(c-b)%83))) for c in range(83) for a,b in itertools.combinations(range(1,42),2)]
if __name__=='__main__':
    rows=json.loads(C.read_bytes())['full']
    allsets=symmetric()
    assert len(set(allsets))==68060 and set(turns())<=set(allsets)
    todo=set(allsets)-set(turns())
    # D and its negative exchange roles on negating the moves and all ranks.
    # This reflection need not preserve P, so only use it if -P=P+constant.
    src=b''.join(sorted(todo))
    out={};rest=bytearray()
    for p in shapes():
        out[p],left=stage(rows,src,5,p,[20000])
        for i in range(0,len(left),5):rest.extend(bytes([p])+left[i:i+5])
        T.with_suffix('.json').write_text(json.dumps(out))
        T.with_suffix('.bin').write_bytes(rest)
