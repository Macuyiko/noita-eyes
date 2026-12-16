# N1282: Gate-2 Conjugated-Space `(R_tilde, B_tilde)` 24-Replica Parallel Tempering Capability Calibration

## 1. Purpose & Formulation
Tests whether eliminating `P_0` by working directly in conjugated ciphertext space (`R_tilde = P_0 o R^s o P_0^{-1}` as an 83-cycle `cyc[0..82]`, plus `B_tilde = P_0 o B o P_0^{-1}`) and applying 24-replica Parallel Tempering (Replica-Exchange MCMC, geometric temperatures `T in [0.15, 5.0]`, 24 threads) can recover completely arbitrary random unknown `(P_0, B) in S_83 x S_83` from the exact corpus isomorph topology (`12` isomorphs including a length-2 ratio `[1, -2]` and length-4 commutator `[1, 2, -1, -2]`, `240` observed edges, known word schedules `z`).

## 2. Planted Calibration Results (`scratch/gate2_conjugated_pt_calib.py`, `203.7s`, `48.0M` steps)
- True planted energy: `E = 0 / 240`.
- Epoch `1/40` (`1.2M` steps, `2.2s`): `best_E = 165 / 240`
- Epoch `5/40` (`6.0M` steps, `18.7s`): `best_E = 155 / 240`
- Epoch `10/40` (`12.0M` steps, `43.4s`): `best_E = 151 / 240`
- Epoch `20/40` (`24.0M` steps, `93.8s`): `best_E = 151 / 240`
- Epoch `40/40` (`48.0M` steps, `203.7s`): `best_E = 150 / 240` (`cold_E = [152, 152, 153, 156]`)

## 3. Conclusion (Honest Negative Capability Boundary)
Even with `P_0` eliminated, known `z`, a length-2 ratio `[1, -2]`, and `48M` parallel-tempering steps across 24 replicas, heuristic MCMC hits a hard glass-transition plateau at `150 / 240` mismatches because words of length `>= 5` in `S_83` lack a smooth local gradient under transpositions. Do **not** run blind heuristic SA/PT on real-corpus unknown `(P_0, B)`.
