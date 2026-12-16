from check import HERE, load_corpus
from collections import Counter
import json
import math


def determinant(matrix):
    last = 1
    for i in range(len(matrix)-1):
        pivot = matrix[i][i]
        assert pivot > 0
        for j in range(i+1, len(matrix)):
            for k in range(i+1, len(matrix)):
                numerator = matrix[j][k]*pivot-matrix[j][i]*matrix[i][k]
                matrix[j][k], remainder = divmod(numerator,last)
                assert remainder == 0
        last = pivot
    return matrix[-1][-1]


row = load_corpus()['E2']
suffix = row[61:]
edges = Counter(zip(suffix,suffix[1:]))
out = Counter(suffix[:-1])
v = sorted(set(suffix)-{suffix[-1]})
matrix = [[(out[x] if x==y else 0)-edges[x,y] for y in v] for x in v]
trees = determinant(matrix)
ways = trees * math.prod(math.factorial(out[x]-1+(x==suffix[-1])) for x in set(suffix))
distinct, rest = divmod(ways, math.prod(math.factorial(n) for n in edges.values()))
result = json.loads((HERE/'result.json').read_text())
assert not rest and distinct == result['total']
left,right = row[39:71],row[74:106]
assert all(a!=b for a,b in zip(left,right))
assert all((left[a]==left[b])==(right[a]==right[b]) for a in range(32) for b in range(32))
assert result['target']==[32-len(set(left)),32]
print('Euler trail count verified',distinct)
