from clip_adjacency import *
K=Path(__file__)
if __name__=='__main__':
    rows=json.loads(C.read_bytes())['full']
    stream=J.with_suffix('.bin').read_bytes()
    counts,rest=bulk(rows,stream,2000000)
    K.with_suffix('.json').write_text(json.dumps(counts))
    K.with_suffix('.bin').write_bytes(rest)
