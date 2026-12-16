from clip_embed import *
R=Path(__file__)
if __name__=='__main__':
    source=D.with_suffix('.bin').read_bytes()
    out=embed(source,50000)
    R.with_suffix('.bin').write_bytes(b''.join(source[i*5:i*5+5] for i,x in enumerate(out) if x<0))
    R.with_suffix('.json').write_text(json.dumps(Counter(out)))
