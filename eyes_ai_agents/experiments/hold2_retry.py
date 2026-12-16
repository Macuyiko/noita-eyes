from hold2_project import *
file=Path(__file__)
def retry(pair):return project(D,pair,seconds=7)
if __name__=='__main__':
    tests,out=json.loads(Path('experiments/hold2_project.json').read_text())
    with ProcessPoolExecutor(max_workers=6)as ex:
        out=list(ex.map(retry,[x[0]for x in out if x[1]=='UNKNOWN']))
    print(Counter(x[1]for x in out))
    file.with_suffix('.json').write_text(json.dumps(out))
