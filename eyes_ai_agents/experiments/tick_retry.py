from tick_tree import *
if __name__=='__main__':
    p=Path(__file__)
    d,start=map(int,sys.argv[1:])
    trial=run((d,start,400000,False))
    fs=[source,p,Z,B]
    p.with_name(f'tick_retry_{d}_{start}.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in fs},coordinates='all nine raw0 or raw1 full, 60 weak ties, 83 cycle',results=[trial]))+'\n')
