"""Independent F9 relation-space closure via F3 realification; no native import."""
import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('f3bits',Path(__file__).resolve().parents[1]/'affine_axis_dependencies/bits.py')
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)

def rows(source):
    # For c=a+bi and z=x+yi, real(c*z)=a*x+2b*y; imag(c*z)=b*x+a*y.
    out=[]
    for r in source:
        a=[c%3 for c in r];b=[c//3 for c in r]
        out.append(a+[(2*c)%3 for c in b]);out.append(b+a)
    return out

def canonical(source,n):return B.rref([B.pack(r) for r in rows(source)],2*n)

def collision(basis,n):
    signatures=[(1<<i,0) for i in range(2*n)]
    for a,b in basis:
        low=(a|b)&-(a|b);p=low.bit_length()-1
        assert a&low
        signatures[p]=(b,a^low)
    for i in range(n):
        for j in range(i+1,n):
            # Check BOTH components, never an equality between arbitrary doubled columns.
            if signatures[i]==signatures[j] and signatures[i+n]==signatures[j+n]:return [i,j]
    return [-1,-1]

def closure(initial,maps):
    n=len(maps[0]);basis=canonical(initial,n);assert len(basis)%2==0
    history=[len(basis)//2];pair=collision(basis,n)
    if pair[0]>=0:return basis,history,pair
    for _ in range(n+1):
        old=len(basis)
        for m in maps:
            doubled=m+[x+n if x>=0 else -1 for x in m]
            selected=B.inside(basis,doubled,2*n)
            images=[B.transport(r,doubled) for r in selected]
            basis=B.rref(basis+images,2*n);assert len(basis)%2==0
            pair=collision(basis,n)
            if pair[0]>=0:return basis,history+[len(basis)//2],pair
        history.append(len(basis)//2)
        if old==len(basis):return basis,history,[-1,-1]
    raise AssertionError('finite rank')

def line_kernel(layout):
    # Solve the F3-expanded coefficient system sum c=0, sum c*t=0.
    n=len(layout);ones=[1]*n;zero=[0]*n
    u=[x%3 for x in layout];v=[x//3 for x in layout]
    matrix=[ones+zero,zero+ones,u+[(2*x)%3 for x in v],v+u]
    null=B.kernel(matrix,2*n)
    return [[r[j]+3*r[j+n] for j in range(n)] for r in [B.unpack(row,2*n) for row in null]]
