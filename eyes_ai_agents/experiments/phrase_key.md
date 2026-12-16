# N2213. Reversible keys for the N2212 template and a cross-panel constraint

Raw zero-based coordinates, omit header at 0. All nine panels previously exposed. No independent prediction. First fit W1 and E2, then explicitly refit with E1. Other six checked without changing each completed key. This is a constructive compatibility test, not a reading or an exclusion of other keys.

Each input reads its slot in the 83-card deck, then applies a fixed permutation of positions. All panels use one initial deck. The emitted card goes outside the readable set on every possible move. This prevents doubles for all possible following inputs. The W1 and E2 template is N2212. E1 uses the 4,2,2 variation, repeated two-cell field and one identical edit of the shared passage at raw 50 and 78.

## A consistency check that goes beyond individual repeats

Between two decks a label map sends the card in each position in the first deck to the corresponding card in the second. It stays constant throughout any shared input sequence, including the boundary after it. Composing maps around any loop of states must give identity. Write products with the rightmost map applied first. The exact ranges are encoded in phrase_fast.pins and phrase_path.pins.

W1 and E2 use maps U,V between first and second variable entries within each panel, S,T between second and third, and G,H,K between panels following the first, second and third variable fields. Those same maps also apply through identical adjacent regions. Thus GU=V, HU=VG, HS=TG and KS=TH. A CP-SAT attempt stopped at 55 seconds UNKNOWN. A SAT encoding using one-hot permutations and seven-bit outputs succeeded. The 13-input construction reproduces all 219 body cells. Its E1 extension fails.

For the three-panel case let I,J,L map W1 to E1 on the shared text after each variable field, up to the edit when applicable. N maps the two E1 copies across the edit (both copies have the same edit). Then NI=JS and NJ=LS. After the edit two more maps satisfy the analogous square. In particular J maps W1[65]=6 to E1[63]=26. N maps E1[36]=26 to E1[64]=30. L maps W1[94]=37 to E1[90]=30. Hence S(6)=37, even though 6 is absent on the source side of the W1 repeat used to fit S. The first fitted S had S(6)=20. This is a **conditional constraint on the hidden map**, not a new symbol forecast. Joint refitting achieved all equations, 190108 conflicts at 450000 budget.

## Construction and test

Propagate relative maps between chunk boundaries. For each connected component allocate one representative deck, pin the entries needed for its reads and leave the preceding output cards outside the readable positions. A run of ordinary left rotations followed by one unique head per chunk type implements the transfer to the next boundary. Its permutation is determined by the two decks. Assert that every occurrence of the same head gives the identical permutation. All choices of segmentation and head sets are engineering choices, not inferred lettering.

The first three-panel key uses 21 heads and reads head zero 254/317 times. It fails on raw 3 of all other panels. For sensitivity, randomize ordinary reads among 17 even positions 0..32 (all apply the same left rotation), with 20 distinct terminating heads. Exclude adjacent repeated inputs. 95 of 100 construction attempts succeeded, with 95 distinct patterns even after canonical renaming. Of these 77 use all 37 positions, 17 use 36 and one uses 35. None reads further than eight body cells in any other panel. This sample is not a probability estimate. The retained maps, chunk choices and randomized deck completions allow extensive overfitting.

Independent inverse-position replay in phrase_audit checks the common template, all row permutations, all landings, all reads and key hashes. phrase_fold has 25 generated consistency checks. Reproduce with python -B experiments/NAME.py for phrase_fold, phrase_map (ortools), phrase_fast, phrase_third, phrase_path (the latter three require python-sat), phrase_key, phrase_trio, phrase_var, phrase_audit. Solver choices can change witnesses, so use the saved JSON for auditing these exact examples. Hashes and full keys alongside scripts.
