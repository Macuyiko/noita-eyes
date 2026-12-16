from generate import *
def main():
    rows=list(json.loads((ROOT/'data/corpus.json').read_bytes())['full'].values())
    out={}
    for k in [1,2,3]:
        fields=[len(rows),*[v for row in rows for v in [len(row),*row]]]
        (HERE/'loose.in').write_text(' '.join(map(str,[83,k,*fields])))
        (HERE/'loose_physical.in').write_text(' '.join(map(str,[k,*fields])))
        cmd=['docker','run','--rm','--cpus=8','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
            f'/case/loose_sets < /case/loose.in > /case/loose{k}.sets && cd /tmp && split -n l/8 /case/loose{k}.sets job && ls job* | xargs -P8 -I@ sh -c "/case/loose_physical @ < /case/loose_physical.in > fit@ 2> log@" && cat fitjob* > /case/loose{k}.fits && cat logjob* > /case/loose{k}.logs']
        subprocess.run(cmd,check=True)
        counts=[list(map(int,l.split())) for l in (HERE/f'loose{k}.logs').read_text().splitlines()]
        out[k]=[sum(r[1] for r in counts),sum(r[2] for r in counts)];print(k,out[k],flush=True)
    (HERE/'loose.json').write_text(json.dumps(out))
if __name__=='__main__':main()
