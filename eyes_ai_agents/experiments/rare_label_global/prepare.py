from run import *
def main():
    d=json.loads((ROOT/'data/corpus.json').read_text());rows=[d['full'][n] for n in d['names']]
    for k in [0,1]:
        fixed,chunks=setup(rows,k)
        with (HERE/f'case{k}.in').open('w') as f:
            for row in rows:print(len(row),*row,file=f)
            for size in range(1,5):
                vals=chunks[size];print(len(vals),file=f)
                for i,t,z in vals:print(i,t,file=f)
if __name__=='__main__':main()
