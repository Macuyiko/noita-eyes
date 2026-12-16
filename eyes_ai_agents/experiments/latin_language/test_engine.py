"""Before-fit Latin probability, exact-null, N06 cache and resource checks."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.latin_language import run as engine
from experiments.latin_language.check import ScalarLatin,invariants


def main():
    corpus=engine.old.load_corpus()
    pinned=engine.fixed_mask(corpus)
    metadata=[]
    for index in range(16):
        raw,_=engine.control(corpus,pinned,engine.SEED+400+index)
        actual=invariants(raw,corpus,pinned)
        assert actual==engine.control_invariants(raw,corpus,pinned)
        assert actual['changed_cells']>0 and not actual['global_renaming_equivalent']
        metadata.append(actual)
    print('PASS:16count/motif-preserving controls; changed-cell range',
          min(item['changed_cells'] for item in metadata),max(item['changed_cells'] for item in metadata),flush=True)
    rng=np.random.default_rng(2026102717)
    lengths={name:len(corpus[name]) for name in engine.NAMES}
    for mode in engine.MODES:
        model,scalar=engine.build_model(mode),ScalarLatin(mode)
        size=model['size']
        assert scalar.alphabet==model['alphabet']
        assert all(len(scalar.sources[name])==count for name,count in model['source_character_counts'].items())
        assert np.allclose(model['unigrams'],[scalar.p1[c] for c in scalar.alphabet])
        for _ in range(512):
            letters=rng.integers(size,size=4)
            gram=''.join(model['alphabet'][letter] for letter in letters)
            index=((letters[0]*size+letters[1])*size+letters[2])*size+letters[3]
            assert math.isclose(model['quad_scores'][index],scalar.conditional(gram),abs_tol=1e-10)
        for index in range(2):
            plain,offset=engine.plain_passage(model,lengths,index)
            assert sum(map(len,plain.values()))==1036
            assert len(scalar.sources[engine.CALIBRATION[index]][offset:offset+1036])==1036
        segments=[rng.integers(83,size=n,dtype=np.int64) for n in (59,61,67)]
        grams,counts,affected,affected_sizes=engine.old.layout(segments)
        mono=engine.old.monogram_table(sum(map(len,segments)),model['unigrams'])
        key=rng.integers(size,size=83,dtype=np.int64)
        letter_counts=np.bincount(key[np.concatenate(segments)],minlength=size)
        scores=np.array([engine.old.gram_score(key,gram,model['quad_scores'],size) for gram in grams])
        marks=np.zeros(len(grams),dtype=np.int64)
        touched=np.empty(len(grams),dtype=np.int64)
        trial_scores=np.empty(len(grams))

        def full_score(mapping):
            decoded=[mapping[segment] for segment in segments]
            text=[''.join(model['alphabet'][letter] for letter in row) for row in decoded]
            first=engine.old.score_segments(decoded,model)['total']
            assert math.isclose(first,scalar.score(text)['total'],abs_tol=1e-7)
            return first

        for step in range(1,257):
            first=int(rng.integers(83))
            second=int(rng.integers(83)) if step%2 else -1
            old=int(key[first])
            new=int(key[second]) if second>=0 else int(rng.integers(size))
            if new==old:
                continue
            before=key.copy()
            previous=full_score(key)
            delta,used,mass=engine.old.trial_delta(key,first,second,new,counts,letter_counts,grams,affected,
                affected_sizes,model['quad_scores'],mono,size,scores,marks,step,touched,trial_scores)
            assert math.isclose(delta,full_score(key)-previous,abs_tol=1e-8)
            if step%3:
                letter_counts[old]-=mass
                letter_counts[new]+=mass
                for item in range(used):
                    scores[touched[item]]=trial_scores[item]
            else:
                key[:]=before
            assert np.array_equal(letter_counts,np.bincount(key[np.concatenate(segments)],minlength=size))
            assert np.allclose(scores,[engine.old.gram_score(key,gram,model['quad_scores'],size) for gram in grams])
        best,selected,_=engine.old.anneal(grams,counts,affected,affected_sizes,model['quad_scores'],mono,
                                        model['unigrams'],2000,2026102717)
        assert math.isclose(best,full_score(selected),abs_tol=1e-7)
        print(mode,'512scalar probabilities,256cache trials,best-state replay and both Ovid resource lengths pass',flush=True)
    print('PASS:pre-fit Latin/source/strong-null/scoring gates; no target map fit in this test')


if __name__=='__main__':
    main()
