"""Tiny oracle: literal hidden-deck enumeration and explicit pooled blind beams."""
from itertools import permutations, product
import random


def main():
    rng = random.Random(118380)
    eliminated = checked = 0
    for _ in range(40):
        actions = rng.sample(list(permutations(range(4))), 3)
        root = rng.choice(list(permutations(range(4))))
        truth = tuple(rng.randrange(3) for _ in range(5))
        def emit(root, g, word):
            out = []
            for p in word:
                out.append(root[p])
                root = root[1:]+root[:1] if p else tuple(root[i] for i in g)
            return tuple(out)
        ct = emit(root, actions[0], truth)
        single, pooled = [set() for i in range(6)], [set() for i in range(6)]
        for root in permutations(range(4)):
            for j, g in enumerate(actions):
                root1, word = root, ()
                for i, c in enumerate(ct, 1):
                    p = root1.index(c)
                    if p >= 3:
                        break
                    word += (p,)
                    pooled[i].add(word)
                    if j==0: single[i].add(word)
                    root1 = root1[1:]+root1[:1] if p else tuple(root1[k] for k in g)
        weights = [[rng.randint(-9,0) for _ in range(3)] for _ in range(4)]
        def score(w):
            return sum(weights[a][b] for a,b in zip((3,)+w,w))
        for width in (1,2,4,8):
            beam = {()}
            for t in range(1,6):
                alive = sorted((w for w in pooled[t] if w[:-1] in beam),
                               key=lambda w:(-score(w),w))
                beam = set(alive[:width])
                dominating = sum(w!=truth[:t] and all(
                    w[:i]==truth[:i] or score(w[:i])>score(truth[:i])
                    for i in range(1,t+1)) for w in single[t])
                if dominating>=width:
                    assert truth[:t] not in beam
                    eliminated += 1
                checked += 1
    assert eliminated
    print(f"{checked} comparisons; {eliminated} certified eliminations all confirmed")


if __name__=="__main__":
    main()
