# N2196 — Which letters carry the shuffle test?

All data previously exposed. No prediction split. Coordinates are zero-based, header included, half-open. W1 and E2 from data/corpus.json full. This is a feasibility test conditional on equal inputs, with arbitrary initial deck, no numeric interpretation of labels. It does not test the original paperclip, arbitrary n-class XGAK, or glibc in general.

## Experiment

An ordinary update moves each old slot x to x-1 modulo 83. One exceptional update after W1[a] and one after E2[b] instead move x to P[x]. Both start from the same deck. P alone comes from the first 82 glibc rand draws after one srand, swapping entries of identity at i and rand()%(i+1) for i descending 82..1 or ascending 1..82. Test the resulting array and its inverse. A different scale of the ordinary step relative to the generated array would be a different recipe.

The initial pass used N2189's 13 schedules and restrictions. seed_links and seed_fast accepted 432 known-key and unused-slot variants, including repeats. seed_run.json records the calendar pass. seed_draw.json records independent Python/C++ agreement on 1,011 seeds. The broader pass below supersedes the narrower negative result.

## Necessary conditions for the broader pass

Assume equal inputs at W1[i], E2[i+5], W1[i+30], E2[i+40] for i in [32,57). No other ties, alphabet cap, trigger read constraint or double restriction. Allow a in [57,62), b in [62,72), so d=b-a covers 1..14. Write r(c) for initial slot minus b. For the four ciphertext labels A,B,C,D at a column, equal reads require

    r(B) = r(A)+5
    P(r(C)+d) = r(A)+d+29
    P(r(D)) = r(A)+39

All arithmetic is mod 83. Set G(x)=inverseP(x+39). Column 33 gives G(r(25))=r(77) and r(3)=r(25)+5. Column 53 gives G(r(77))=r(3). Thus enumerate every x satisfying G(G(x))=x+5. These three ties alone are a filter, not the exclusion. Propagate from r(25)=x in either direction along all connected equations, rejecting contradictions and slot collisions. This reaches 55 labels. The isolated four-label component at column 39 can be ignored for a necessary test. Of 25 columns only ten are fully covered by repeat-supported positions, representing five different tuples.

seed_gap_run.json records zero survivors on [0,10000000), [1483228800,1633046400) and 1792547164, four recipes each (639,270,404 combinations including duplicates). Also zero on 100,000 MT uniform shuffle controls. All 650 replay cases passed at their own d, from 13 prior fits with 49 variants each permuting images of unobserved slots. These are related positive controls. No inference of rarity for the alignment itself.

## Repeat-supported comparison

At the same a=60,b=63, allow all slots and require precisely one exceptional input 0 per panel. Use only the 47 W1/E2 repeat-supported links from column_orbit.fixed. Their label graph splits into six components of size 2,2,4,4,5,7. Enumerate assignments per component and join disjoint placements, then match remaining labels to free positions. seed_weak.json contains the first fit per recipe at 1792547164. Direct deck replay checked every cell of both panels and every tie. They use 75,73,74,73 distinct inputs respectively. No minimization or double restriction. These fits establish compatibility only. They explain why the wider alignment result cannot justify rejecting the seed from repeats alone.

## Reproduction

Run seed_gap.py, compile seed_gap.cpp with g++ -O3 -march=native -static -fopenmp to tmp/seed_gap.exe, run seed_gap_run.py and seed_weak.py. For the initial pass run seed_links.py and seed_fast.py and compile the corresponding cpp files and seed_draw.cpp with the same options using -O3, -O2 and -O0 respectively, then run seed_run.py and seed_draw.py. JSON records input hashes and control/key digests.
