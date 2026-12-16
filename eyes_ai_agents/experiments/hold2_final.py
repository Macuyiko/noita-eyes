from hold2_project import *
file=Path(__file__)
def final(pair):return project(D,pair,seconds=50)
if __name__=='__main__':
    out=json.loads(Path('experiments/hold2_retry.json').read_text())
    with ProcessPoolExecutor(max_workers=5)as ex:res=list(ex.map(final,[x[0]for x in out if x[1]=='UNKNOWN']))
    print(res)
    file.with_suffix('.json').write_text(json.dumps(res))
