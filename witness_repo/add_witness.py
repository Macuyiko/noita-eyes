#!/usr/bin/env python3
"""Add a fully replaying witness to this witness repository.

The script is deliberately self-contained: it uses only the Python standard
library and carries the nine authoritative ciphertexts, the canonical default
isomorph policy and the two optional policy tables as embedded data. It never
imports anything from the repository that produced a candidate.

What it does with a candidate JSON file:

* accepts ``{"operations": [[...]], "initial_deck": [...]}`` (also
  ``permutations``/``table``), a nested ``{"witness": {...}}`` or a bare 2-D
  array of permutation rows;
* replays all nine messages from the embedded authoritative ciphertexts and
  refuses anything short of 1036/1036 decoded cards (distinct selectors, valid
  permutation rows, reversible top-card replay, matching saved PT);
* detects the policy the candidate already carries (``target``/
  ``policy_patterns``): the curated 13-set exclude-first policy, the
  site18+prefixes+exclusive-markers policy, a ``_lit`` literal-section policy,
  or the generic closure of its own patterns; candidates without policy
  metadata fall back to the canonical original-18 site policy (E4:68
  unlinked);
* rescores isomorph patterns and equality groups by replay, deduces the
  deckstyle (shared/per-message x ordered/shuffled) and the extra tags
  (``without-marker``, ``literal``, ``community``, ``seedN``);
* writes ``witnesses/<derived name>.json`` in a compact format (integer lists
  on one line) and rebuilds ``witnesses/index.json``.

Typical use::

    uv run --no-project --python 3.13 python add_witness.py path/to/witness.json
    python add_witness.py path/to/witness.json --dry-run
    python add_witness.py --rebuild-index
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEMA = "witness-repo/1"
INDEX_SCHEMA = "witness-repo/index/1"

# --------------------------------------------------------------------------
# Embedded canonical data. Generated from the clean_gak community_repro
# pipeline: data.json (authoritative CT), target_classes('site18_e4c0')
# (default policy), the curated curated_policy_20261001 isomorph source and
# prefix_markers_20261002/a37_warm38/policy.json (prefix policy).
# --------------------------------------------------------------------------
_EMBEDDED_JSON = r"""
{"names":["E1","W1","E2","W2","E3","W3","E4","W4","E5"],"messages":{"E1":[50,66,5,48,62,13,75,29,24,61,42,70,66,62,32,14,81,8,15,78,2,29,13,49,1,80,82,40,63,81,21,19,0,40,51,65,26,14,21,70,47,44,48,42,19,48,13,47,19,49,72,31,5,24,3,43,59,67,33,49,41,60,21,26,30,5,25,20,71,11,74,56,4,74,19,71,4,51,41,43,80,72,54,63,79,81,15,16,44,31,30,12,33,57,28,13,64,43,48],"W1":[80,66,5,48,62,13,75,29,24,61,42,70,66,62,32,14,81,8,15,78,2,29,13,49,1,29,11,30,52,81,21,19,0,25,26,54,20,14,21,70,47,44,48,42,19,48,13,47,19,49,44,26,59,77,64,43,79,28,72,64,1,30,73,23,67,6,33,25,64,81,68,46,17,36,13,17,21,68,13,9,46,67,57,34,62,82,15,10,73,62,2,11,65,72,37,44,10,43,68,62,9,34,18],"E2":[36,66,5,48,62,13,75,29,24,61,42,70,66,62,32,14,81,8,15,78,2,29,13,49,1,69,76,52,9,48,66,80,22,64,57,40,49,78,3,16,56,19,47,40,80,6,13,64,29,49,64,63,6,49,31,13,16,10,45,24,26,77,10,60,81,61,34,54,70,21,15,4,66,77,42,37,30,22,0,11,41,72,57,20,23,57,65,41,23,18,72,42,5,3,26,78,8,5,54,45,77,25,64,61,16,44,54,51,20,63,25,11,26,45,53,60,38,34],"W2":[76,66,5,49,75,54,69,46,32,1,42,60,26,48,50,80,32,24,55,61,47,12,21,12,49,54,34,25,36,15,56,55,20,9,8,62,13,82,9,44,29,60,53,82,42,80,5,43,71,3,80,77,47,78,34,25,62,18,10,49,62,64,52,81,11,66,62,13,47,17,52,70,26,23,32,31,64,23,35,32,50,6,1,25,8,37,47,43,26,76,65,68,80,17,7,45,63,14,53,63,60,16],"E3":[63,66,5,49,75,54,2,60,29,40,78,47,60,75,67,71,60,2,65,7,47,14,45,74,59,41,80,13,60,13,81,22,35,50,40,39,2,59,48,31,76,2,80,75,1,56,67,11,21,8,40,65,45,75,55,39,60,42,13,3,22,57,2,6,58,9,70,1,58,56,63,68,25,79,7,20,19,64,2,66,73,30,71,16,12,30,65,37,20,13,22,63,18,46,64,59,41,81,82,22,78,36,47,17,4,6,17,5,36,79,63,1,64,69,15,43,4,58,56,31,14,64,58,18,44,78,69,1,0,46,20,71,73,25,35,8,24],"W3":[34,66,5,49,75,54,23,74,11,13,28,26,19,48,67,57,37,60,34,28,74,10,17,32,11,18,19,43,19,81,42,4,62,9,46,49,32,51,76,58,4,43,47,17,67,79,21,32,44,16,30,37,26,28,41,68,57,34,51,10,69,70,8,6,46,43,18,39,47,43,15,13,33,30,35,62,37,0,37,5,38,55,37,13,40,25,9,21,11,64,5,79,42,68,11,71,11,48,3,67,61,40,22,14,35,50,61,39,11,2,66,49,51,53,17,73,36,75,74,54,24,30,54,70],"E4":[27,66,5,49,75,54,2,60,29,40,2,55,9,15,59,18,68,3,36,5,47,77,44,38,1,18,28,76,4,34,60,63,58,80,17,54,79,75,48,54,55,19,62,64,14,47,51,70,75,5,11,47,45,58,68,69,79,25,38,45,73,47,68,50,34,45,78,26,79,57,4,56,22,60,18,75,43,60,59,67,63,42,49,33,40,65,79,77,7,3,26,62,31,78,26,57,69,40,4,23,26,13,67,42,38,72,11,39,65,60,25,6,80,66,68,77,59,78,19],"W4":[77,66,5,49,75,54,2,60,29,40,2,55,9,15,59,18,68,3,36,5,47,60,21,80,1,72,55,16,82,35,57,19,1,66,18,27,39,17,74,81,39,14,78,0,25,65,43,66,64,38,81,23,24,50,57,30,71,75,26,68,54,57,56,50,71,73,14,21,8,32,26,63,5,37,19,43,66,47,53,34,66,23,73,31,54,38,77,67,11,63,79,6,22,21,51,69,74,21,5,17,67,37,29,21,60,14,82,44,30,4,20,42,35,1,31,54,46,20,40,30],"E5":[33,66,5,49,75,54,2,60,29,40,2,55,9,15,59,18,68,3,36,5,47,33,21,59,44,18,28,76,59,34,60,63,79,27,12,54,5,49,48,54,55,52,62,72,69,10,57,22,58,48,67,53,7,34,32,30,31,19,26,8,34,46,7,30,71,55,34,75,54,9,6,60,5,23,25,45,42,80,25,12,22,76,20,51,62,21,40,9,41,10,44,73,8,33,70,73,6,31,21,72,5,40,61,51,42,66,64,74,61,25,63,42,24,41]},"default_patterns":[{"key":"site01","pattern":"A.....BCD.ED.BE.CA","score":28.0,"instances":[["W1",34],["W1",64],["E2",39],["E2",74]],"skips":{}},{"key":"site02","pattern":"ABC..D...D......E.A...F...FB.EC.F","score":21.43,"instances":[["E4",68],["W4",71]],"skips":{"E4@68":[0]}},{"key":"site03","pattern":"AB..C...A.DEF.BF.DB.EC","score":21.32,"instances":[["W1",30],["E2",35]],"skips":{}},{"key":"site04","pattern":"AB...C...C......D.A...E...EB.D","score":20.91,"instances":[["E4",68],["W4",71],["E5",69]],"skips":{"E4@68":[0]}},{"key":"site05","pattern":"AB......A.C.D.BD.CB","score":20.75,"instances":[["E1",30],["W1",30],["E2",35]],"skips":{}},{"key":"site06","pattern":"A.B.CB.AC","score":19.53,"instances":[["E1",40],["E1",68],["W1",40],["W1",70],["E2",45],["E2",80]],"skips":{}},{"key":"site07","pattern":"A..BAC........B..DE.F....E.DF.C","score":17.57,"instances":[["W4",36],["E5",35]],"skips":{}},{"key":"site08","pattern":"A.....BCD.ED.BE.CA..F....F","score":17.52,"instances":[["W1",34],["W1",64]],"skips":{}},{"key":"site09","pattern":"A.....BCD.ED.BE.CAF....F","score":17.5,"instances":[["E2",39],["E2",74]],"skips":{}},{"key":"site10","pattern":"A..BC.D....AB.......DC","score":15.04,"instances":[["E1",1],["W1",1],["E2",1]],"skips":{}},{"key":"site11","pattern":"A...A......B.....C...C..B","score":12.78,"instances":[["E3",64],["E4",73],["W4",76],["E5",74]],"skips":{}},{"key":"site12","pattern":"AB.C....B.AC..B","score":9.74,"instances":[["E4",51],["E5",52]],"skips":{}},{"key":"site13","pattern":"A.B..B.A","score":9.74,"instances":[["E1",40],["E1",68],["W1",40],["W1",70],["E2",45],["E2",80],["E3",101]],"skips":{}},{"key":"site14","pattern":"AB.C....B.AC","score":9.15,"instances":[["E4",51],["W4",53],["E5",52]],"skips":{}},{"key":"site15","pattern":"A.....A..B....C...C........B","score":6.03,"instances":[["E4",59],["E5",60]],"skips":{"E4@59":[9]}},{"key":"site16","pattern":"A........A.B.C..C.B","score":5.94,"instances":[["W1",59],["E3",90]],"skips":{}},{"key":"site17","pattern":"A...B...B........A","score":5.01,"instances":[["E3",77],["E4",2],["W4",2],["E5",2]],"skips":{}},{"key":"site18","pattern":"A..B.B.......A","score":3.46,"instances":[["W2",18],["E3",24],["W3",23]],"skips":{}}],"default_groups":144,"curated_patterns":[{"key":"set_1","pattern":"A.....BCD.ED.BE.CA","instances":[["W1",34],["W1",64],["E2",39],["E2",74]]},{"key":"set_2","pattern":"AB...C...C......D.A...E...EB.D","instances":[["E4",68],["W4",71],["E5",69]]},{"key":"set_2p","pattern":"ABC..D...D......E.A...F...FB.EC.F","instances":[["E4",68],["W4",71]]},{"key":"set_2m","pattern":"A...A......B.....C...C..B","instances":[["E3",64],["E4",73],["W4",76],["E5",74]]},{"key":"set_3","pattern":"AB.C....B.AC","instances":[["E4",51],["W4",53],["E5",52]]},{"key":"set_3p","pattern":"AB.C....B.AC..B","instances":[["E4",51],["E5",52]]},{"key":"set_4","pattern":"A..B.B.......A","instances":[["W2",18],["E3",24],["W3",23]]},{"key":"set_C0","pattern":"A.....BCD.ED.BE.CAF....F","instances":[["E2",39],["E2",74]]},{"key":"set_C1","pattern":"A.....BCD.ED.BE.CA..F....F","instances":[["W1",34],["W1",64]]},{"key":"set_M","pattern":"A.B.CB.AC","instances":[["E1",40],["E1",68],["W1",40],["W1",70],["E2",45],["E2",80]]},{"key":"set_Mm","pattern":"A.B..B.A","instances":[["E1",40],["E1",68],["W1",40],["W1",70],["E2",45],["E2",80],["E3",101]]},{"key":"set_S","pattern":"A..BAC........B..DE.F....E.DF.C","instances":[["W4",36],["E5",35]]},{"key":"set_F","pattern":"AB......A.C.D.BD.CB","instances":[["E1",30],["W1",30],["E2",35]]}],"curated_skips_rule":"column_zero_every_occurrence","prefix_patterns":[{"key":"site01","pattern":"A.....BCD.ED.BE.CA","score":28.0,"instances":[["W1",34],["W1",64],["E2",39],["E2",74]],"skipped_columns":{}},{"key":"site02","pattern":"ABC..D...D......E.A...F...FB.EC.F","score":21.43,"instances":[["E4",68],["W4",71]],"skipped_columns":{"E4@68":[0]}},{"key":"site03","pattern":"AB..C...A.DEF.BF.DB.EC","score":21.32,"instances":[["W1",30],["E2",35]],"skipped_columns":{}},{"key":"site04","pattern":"AB...C...C......D.A...E...EB.D","score":20.91,"instances":[["E4",68],["W4",71],["E5",69]],"skipped_columns":{"E4@68":[0]}},{"key":"site05","pattern":"AB......A.C.D.BD.CB","score":20.75,"instances":[["E1",30],["W1",30],["E2",35]],"skipped_columns":{}},{"key":"site06","pattern":"A.B.CB.AC","score":19.53,"instances":[["E1",40],["E1",68],["W1",40],["W1",70],["E2",45],["E2",80]],"skipped_columns":{}},{"key":"site07","pattern":"A..BAC........B..DE.F....E.DF.C","score":17.57,"instances":[["W4",36],["E5",35]],"skipped_columns":{}},{"key":"site08","pattern":"A.....BCD.ED.BE.CA..F....F","score":17.52,"instances":[["W1",34],["W1",64]],"skipped_columns":{}},{"key":"site09","pattern":"A.....BCD.ED.BE.CAF....F","score":17.5,"instances":[["E2",39],["E2",74]],"skipped_columns":{}},{"key":"site10","pattern":"A..BC.D....AB.......DC","score":15.04,"instances":[["E1",1],["W1",1],["E2",1]],"skipped_columns":{}},{"key":"site11","pattern":"A...A......B.....C...C..B","score":12.78,"instances":[["E3",64],["E4",73],["W4",76],["E5",74]],"skipped_columns":{}},{"key":"site12","pattern":"AB.C....B.AC..B","score":9.74,"instances":[["E4",51],["E5",52]],"skipped_columns":{}},{"key":"site13","pattern":"A.B..B.A","score":9.74,"instances":[["E1",40],["E1",68],["W1",40],["W1",70],["E2",45],["E2",80],["E3",101]],"skipped_columns":{}},{"key":"site14","pattern":"AB.C....B.AC","score":9.15,"instances":[["E4",51],["W4",53],["E5",52]],"skipped_columns":{}},{"key":"site15","pattern":"A.....A..B....C...C........B","score":6.03,"instances":[["E4",59],["E5",60]],"skipped_columns":{"E4@59":[9]}},{"key":"site16","pattern":"A........A.B.C..C.B","score":5.94,"instances":[["W1",59],["E3",90]],"skipped_columns":{}},{"key":"site17","pattern":"A...B...B........A","score":5.01,"instances":[["E3",77],["E4",2],["W4",2],["E5",2]],"skipped_columns":{}},{"key":"site18","pattern":"A..B.B.......A","score":3.46,"instances":[["W2",18],["E3",24],["W3",23]],"skipped_columns":{}}],"prefix_groups":[[["E1",1],["W1",1],["E2",1],["W2",1],["E3",1],["W3",1],["E4",1],["W4",1],["E5",1]],[["E1",2],["W1",2],["E2",2],["W2",2],["E3",2],["E3",77],["W3",2],["E4",2],["E4",86],["W4",2],["W4",89],["E5",2],["E5",87]],[["E1",3],["W1",3],["E2",3]],[["E1",4],["W1",4],["E2",4]],[["E1",5],["W1",5],["E2",5]],[["E1",6],["W1",6],["E2",6]],[["E1",7],["W1",7],["E2",7]],[["E1",8],["W1",8],["E2",8]],[["E1",9],["W1",9],["E2",9]],[["E1",10],["W1",10],["E2",10]],[["E1",11],["W1",11],["E2",11]],[["E1",12],["W1",12],["E2",12]],[["E1",13],["W1",13],["E2",13]],[["E1",14],["W1",14],["E2",14]],[["E1",15],["W1",15],["E2",15]],[["E1",16],["W1",16],["E2",16]],[["E1",17],["W1",17],["E2",17]],[["E1",18],["W1",18],["E2",18]],[["E1",19],["W1",19],["E2",19]],[["E1",20],["W1",20],["E2",20]],[["E1",21],["W1",21],["E2",21]],[["E1",22],["W1",22],["E2",22]],[["E1",23],["W1",23],["E2",23]],[["E1",24],["W1",24],["E2",24]],[["E1",30],["W1",30],["E2",35]],[["E1",31],["W1",31],["E2",36]],[["E1",32],["W1",32],["E2",37]],[["E1",33],["W1",33],["E2",38]],[["E1",34],["W1",34],["W1",64],["E2",39],["E2",74],["E3",95]],[["E1",35],["W1",35],["W1",65],["E2",40],["E2",75],["E3",96]],[["E1",36],["W1",36],["W1",66],["E2",41],["E2",76],["E3",97]],[["E1",37],["W1",37],["W1",67],["E2",42],["E2",77],["E3",98]],[["E1",38],["W1",38],["W1",68],["E2",43],["E2",78],["E3",99]],[["E1",39],["W1",39],["W1",69],["E2",44],["E2",79],["E3",100]],[["E1",40],["E1",68],["W1",40],["W1",70],["E2",45],["E2",80],["E3",101]],[["E1",41],["E1",69],["W1",41],["W1",71],["E2",46],["E2",81],["E3",102]],[["E1",42],["E1",70],["W1",42],["W1",72],["E2",47],["E2",82],["E3",103]],[["E1",43],["E1",71],["W1",43],["W1",73],["E2",48],["E2",83],["E3",104]],[["E1",44],["E1",72],["W1",44],["W1",74],["E2",49],["E2",84],["E3",105]],[["E1",45],["E1",73],["W1",45],["W1",75],["E2",50],["E2",85],["E3",106]],[["E1",46],["E1",74],["W1",46],["W1",76],["E2",51],["E2",86],["E3",107]],[["E1",47],["E1",75],["W1",47],["W1",77],["E2",52],["E2",87],["E3",108]],[["E1",48],["E1",76],["W1",48],["W1",78],["E2",53],["E2",88]],[["W1",49],["W1",79],["E2",54],["E2",89]],[["W1",50],["W1",80],["E2",55],["E2",90]],[["W1",51],["W1",81],["E2",56],["E2",91]],[["W1",52],["W1",82]],[["W1",53],["W1",83]],[["W1",54],["W1",84]],[["W1",55],["W1",85]],[["W1",56],["W1",86]],[["W1",57],["W1",87]],[["W1",58],["W1",88]],[["W1",59],["W1",89],["E3",90],["E4",15],["W4",15],["E5",15]],[["W1",60],["E3",91],["E4",16],["W4",16],["E5",16]],[["W1",61],["E3",92],["E4",17],["W4",17],["E5",17]],[["W1",62],["E3",93],["E4",18],["W4",18],["E5",18]],[["W1",63],["E3",94],["E4",19],["W4",19],["E5",19]],[["E2",57],["E2",92]],[["E2",58],["E2",93]],[["E2",59],["E2",94]],[["E2",60],["E2",95]],[["E2",61],["E2",96]],[["E2",62],["E2",97]],[["W2",3],["E3",3],["E3",78],["W3",3],["E4",3],["E4",87],["W4",3],["W4",90],["E5",3],["E5",88]],[["W2",4],["E3",4],["E3",79],["W3",4],["E4",4],["E4",88],["W4",4],["W4",91],["E5",4],["E5",89]],[["W2",5],["E3",5],["E3",80],["W3",5],["E4",5],["E4",89],["W4",5],["W4",92],["E5",5],["E5",90]],[["W2",18],["E3",24],["W3",23]],[["W2",19],["E3",25],["W3",24]],[["W2",20],["E3",26],["W3",25]],[["W2",21],["E3",27],["W3",26]],[["W2",22],["E3",28],["W3",27]],[["W2",23],["E3",29],["W3",28]],[["W2",24],["E3",30],["W3",29]],[["W2",25],["E3",31],["W3",30]],[["W2",26],["E3",32],["W3",31]],[["W2",27],["E3",33],["W3",32]],[["W2",28],["E3",34],["W3",33]],[["W2",29],["E3",35],["W3",34]],[["W2",30],["E3",36],["W3",35]],[["W2",31],["E3",37],["W3",36]],[["E3",6],["E3",81],["E4",6],["E4",90],["W4",6],["W4",93],["E5",6],["E5",91]],[["E3",7],["E3",82],["E4",7],["E4",91],["W4",7],["W4",94],["E5",7],["E5",92]],[["E3",8],["E3",83],["E4",8],["E4",92],["W4",8],["W4",95],["E5",8],["E5",93]],[["E3",9],["E3",84],["E4",9],["E4",93],["W4",9],["W4",96],["E5",9],["E5",94]],[["E3",64],["E4",73],["W4",76],["E5",74]],[["E3",65],["E4",74],["W4",77],["E5",75]],[["E3",66],["E4",75],["W4",78],["E5",76]],[["E3",67],["E4",76],["W4",79],["E5",77]],[["E3",68],["E4",77],["W4",80],["E5",78]],[["E3",69],["E4",78],["W4",81],["E5",79]],[["E3",70],["E4",79],["W4",82],["E5",80]],[["E3",71],["E4",80],["W4",83],["E5",81]],[["E3",72],["E4",81],["W4",84],["E5",82]],[["E3",73],["E4",82],["W4",85],["E5",83]],[["E3",74],["E4",83],["W4",86],["E5",84]],[["E3",75],["E4",84],["W4",87],["E5",85]],[["E3",76],["E4",85],["W4",88],["E5",86]],[["E3",85],["E4",10],["E4",94],["W4",10],["W4",97],["E5",10],["E5",95]],[["E3",86],["E4",11],["E4",95],["W4",11],["W4",98],["E5",11],["E5",96]],[["E3",87],["E4",12],["E4",96],["W4",12],["W4",99],["E5",12],["E5",97]],[["E3",88],["E4",13],["E4",97],["W4",13],["W4",100],["E5",13],["E5",98]],[["E3",89],["E4",14],["W4",14],["E5",14]],[["E4",20],["W4",20],["E5",20]],[["E4",51],["W4",53],["E5",52]],[["E4",52],["W4",54],["E5",53]],[["E4",53],["W4",55],["E5",54]],[["E4",54],["W4",56],["E5",55]],[["E4",55],["W4",57],["E5",56]],[["E4",56],["W4",58],["E5",57]],[["E4",57],["W4",59],["E5",58]],[["E4",58],["W4",60],["E5",59]],[["E4",59],["W4",61],["E5",60]],[["E4",60],["W4",62],["E5",61]],[["E4",61],["W4",63],["E5",62]],[["E4",62],["W4",64],["E5",63]],[["E4",63],["W4",65],["E5",64]],[["E4",64],["W4",66],["E5",65]],[["E4",65],["E5",66]],[["E4",66],["E5",67]],[["E4",67],["E5",68]],[["E4",69],["W4",72],["E5",70]],[["E4",70],["W4",73],["E5",71]],[["E4",71],["W4",74],["E5",72]],[["E4",72],["W4",75],["E5",73]],[["E4",98],["W4",101]],[["E4",99],["W4",102]],[["E4",100],["W4",103]],[["W4",36],["E5",35]],[["W4",37],["E5",36]],[["W4",38],["E5",37]],[["W4",39],["E5",38]],[["W4",40],["E5",39]],[["W4",41],["E5",40]],[["W4",42],["E5",41]],[["W4",43],["E5",42]],[["W4",44],["E5",43]],[["W4",45],["E5",44]],[["W4",46],["E5",45]],[["W4",47],["E5",46]],[["W4",48],["E5",47]],[["W4",49],["E5",48]],[["W4",50],["E5",49]],[["W4",51],["E5",50]],[["W4",52],["E5",51]],[["W4",71],["E5",69]]]}
"""
_EMBEDDED = json.loads(_EMBEDDED_JSON)
NAMES = tuple(_EMBEDDED["names"])
MESSAGES = _EMBEDDED["messages"]
PREFIX_GROUPS = [[[cell[0], int(cell[1])] for cell in group]
                 for group in _EMBEDDED["prefix_groups"]]
TOTAL_CARDS = sum(len(MESSAGES[name]) for name in NAMES)


class WitnessError(Exception):
    """Candidate cannot be admitted as a full witness."""


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------
def find(parent, cell):
    parent.setdefault(cell, cell)
    while parent[cell] != cell:
        parent[cell] = parent[parent[cell]]
        cell = parent[cell]
    return cell


def union(parent, a, b):
    a, b = find(parent, a), find(parent, b)
    if a != b:
        parent[max(a, b)] = min(a, b)


def sorted_groups(parent):
    groups = {}
    for cell in parent:
        groups.setdefault(find(parent, cell), []).append(cell)
    merged = [sorted(group, key=lambda c: (NAMES.index(c[0]), c[1]))
              for group in groups.values() if len(group) > 1]
    merged.sort(key=lambda g: (NAMES.index(g[0][0]), g[0][1]))
    return merged


def normalize_patterns(raw):
    """Accept policy_patterns entries plus the embedded default format."""
    entries, literal = [], None
    for item in raw:
        if item.get("key") == "literal" or "pattern" not in item:
            literal = item.get("literal_groups", literal)
            continue
        instances = [(str(name), int(start)) for name, start in item["instances"]]
        skips_raw = item.get("skipped_columns", item.get("skips", {})) or {}
        skips = {str(label): sorted(int(column) for column in columns)
                 for label, columns in skips_raw.items()}
        entries.append({"key": str(item.get("key", "pattern")),
                        "pattern": item["pattern"],
                        "score": item.get("score"),
                        "instances": instances,
                        "skips": skips})
    return entries, literal


def fingerprint(patterns):
    return sorted((entry["pattern"], tuple((name, start) for name, start in entry["instances"]))
                  for entry in patterns)


DEFAULT_PATTERNS, _ = normalize_patterns(_EMBEDDED["default_patterns"])
CURATED_PATTERNS, _ = normalize_patterns(_EMBEDDED["curated_patterns"])
PREFIX_PATTERNS, _ = normalize_patterns(_EMBEDDED["prefix_patterns"])
CURATED_FINGERPRINT = fingerprint(CURATED_PATTERNS)
PREFIX_FINGERPRINT = fingerprint(PREFIX_PATTERNS)


def compile_groups(patterns):
    """Union corresponding pattern columns into transitive equality groups."""
    parent = {}
    for entry in patterns:
        for column in range(len(entry["pattern"])):
            cells = []
            for name, start in entry["instances"]:
                if column in entry["skips"].get(f"{name}@{start}", ()):
                    continue
                cells.append((name, start + column))
            for cell in cells[1:]:
                union(parent, cells[0], cell)
    return sorted_groups(parent)


def literal_sections(messages, min_len=2):
    """Column groups of identical CT in aligned stretches (port of the pipeline)."""
    parent = {}
    names = list(messages)
    for index, first in enumerate(names):
        for second in names[index + 1:]:
            row_a, row_b = messages[first], messages[second]
            column = 0
            limit = min(len(row_a), len(row_b))
            while column < limit:
                end = column
                while end < limit and row_a[end] == row_b[end]:
                    end += 1
                if end - column >= min_len:
                    for step in range(column, end):
                        union(parent, (first, step), (second, step))
                column = end + 1 if end == column else end
    return sorted_groups(parent)


def merge_groups(groups, extra):
    parent = {}
    for group in list(groups) + list(extra):
        for cell in group[1:]:
            union(parent, tuple(group[0]), tuple(cell))
    return sorted_groups(parent)


# --------------------------------------------------------------------------
# Candidate parsing and replay
# --------------------------------------------------------------------------
def load_candidate(path):
    try:
        document = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except Exception as error:  # noqa: BLE001 - report the parse problem verbatim
        raise WitnessError(f"{path}: not valid JSON: {error}") from error
    source = document.get("witness") if isinstance(document, dict) else None
    root = source if isinstance(source, dict) else document
    raw_rows = root if isinstance(root, list) else (
        root.get("operations") or root.get("permutations") or root.get("table"))
    if not isinstance(raw_rows, list) or not raw_rows or not isinstance(raw_rows[0], list):
        raise WitnessError(f"{path}: no nonempty permutations/operations array")
    size = len(raw_rows[0])
    rows = []
    for index, row in enumerate(raw_rows):
        if not isinstance(row, list) or len(row) != size or sorted(row) != list(range(size)):
            raise WitnessError(f"{path}: operation row {index} is not a permutation of 0..{size - 1}")
        rows.append([int(value) for value in row])
    selectors = {}
    for symbol, row in enumerate(rows):
        if row[0] in selectors:
            raise WitnessError(f"{path}: rows {selectors[row[0]]} and {symbol} share selector {row[0]}")
        selectors[row[0]] = symbol
    if isinstance(root, dict):
        meta = dict(root)
    else:
        meta = {}
    meta["_size"] = size
    meta["_selectors"] = selectors
    meta.pop("witness", None)
    decks = root.get("initial_decks") if isinstance(root, dict) else None
    if decks is None:
        initial_deck = list(root.get("initial_deck") or range(size)) if isinstance(root, dict) else list(range(size))
        if sorted(initial_deck) != list(range(size)):
            raise WitnessError(f"{path}: initial_deck is not a permutation of 0..{size - 1}")
        per_message = None
    else:
        initial_deck = None
        if isinstance(decks, dict):
            per_message = {name: list(decks[name]) for name in NAMES if name in decks}
        elif isinstance(decks, list) and len(decks) == len(NAMES):
            per_message = dict(zip(NAMES, ([int(v) for v in row] for row in decks)))
        else:
            raise WitnessError(f"{path}: initial_decks must be a name dict or nine rows")
        if not per_message:
            raise WitnessError(f"{path}: initial_decks is empty")
        for name, deck in per_message.items():
            if sorted(deck) != list(range(size)):
                raise WitnessError(f"{path}: initial_decks[{name}] is not a permutation")
        if len({tuple(deck) for deck in per_message.values()}) == 1:
            initial_deck = next(iter(per_message.values()))  # uniform decks are shared
            per_message = None
    return {"path": Path(path), "rows": rows, "initial_deck": initial_deck,
            "per_message": per_message, "meta": meta, "size": size,
            "selectors": selectors, "source_bytes": Path(path).read_bytes()}


def decode(candidate):
    """Replay NAMES against embedded CT; require every card and check saved PT."""
    rows, selectors = candidate["rows"], candidate["selectors"]
    plaintexts, failures = {}, []
    decoded = 0
    for name in NAMES:
        cards = MESSAGES[name]
        deck = list(candidate["per_message"][name] if candidate["per_message"] else candidate["initial_deck"])
        out = []
        for column, card in enumerate(cards):
            try:
                position = deck.index(card)
            except ValueError:
                failures.append(f"{name}:{column} card {card} is not in the deck")
                break
            if position not in selectors:
                failures.append(f"{name}:{column} card {card} at position {position} has no selector row")
                break
            deck = [deck[index] for index in rows[selectors[position]]]
            if deck[0] != card:  # should be unreachable for valid permutation rows
                raise WitnessError(f"{name}:{column}: internal top-card replay check failed")
            out.append(selectors[position])
            decoded += 1
        plaintexts[name] = out
    if failures or decoded != TOTAL_CARDS:
        raise WitnessError("partial witness, not a full nine-message replay: " + "; ".join(failures[:3]))
    saved = candidate["meta"].get("plaintexts")
    if isinstance(saved, dict):
        for name in NAMES:
            stored = saved.get(name)
            if stored is not None and [int(v) for v in stored] != plaintexts[name]:
                raise WitnessError(f"saved plaintext for {name} disagrees with replay (refusing stale PT)")
    return plaintexts


# --------------------------------------------------------------------------
# Policy detection and scoring
# --------------------------------------------------------------------------
def detect_policy(candidate):
    meta = candidate["meta"]
    raw = meta.get("policy_patterns")
    target = str(meta.get("target") or "")
    if isinstance(raw, list) and raw:
        patterns, literal_groups = normalize_patterns(raw)
        if not patterns:
            raise WitnessError("policy_patterns contains no patterns")
        literal_flag = bool(literal_groups)
        if fingerprint(patterns) == CURATED_FINGERPRINT:
            patterns = [dict(entry,
                             skips={f"{name}@{start}": [0] for name, start in entry["instances"]})
                        for entry in patterns]
            groups = None
            slug, rule = "curated-exclude-first", "column_zero"
        elif literal_groups or target.endswith("_lit") or "_lit" in target:
            groups = merge_groups(compile_groups(patterns), literal_sections(MESSAGES))
            slug, rule = "site18-e4c68-lit", None
            literal_flag = True
        elif fingerprint(patterns) == PREFIX_FINGERPRINT or "prefixes_exclusive_markers" in target:
            groups = [list(group) for group in PREFIX_GROUPS]
            slug, rule = "site18-e4c68-prefix-markers", None
        else:
            groups = compile_groups(patterns)
            rule = "column_zero" if all(
                0 in entry["skips"].get(f"{name}@{start}", ())
                for entry in patterns for name, start in entry["instances"]) else None
            slug = re.sub(r"[^a-z0-9.-]+", "-", target.lower()).strip("-") or "embedded"
        return {"slug": slug, "patterns": patterns, "groups": groups, "rule": rule,
                "literal": literal_flag}
    patterns = [dict(entry) for entry in DEFAULT_PATTERNS]
    return {"slug": "site18-e4c68", "patterns": patterns, "groups": None,
            "rule": None, "literal": False}


def policy_from_preset(name):
    if name == "site18-e4c68":
        return {"slug": name, "patterns": [dict(e) for e in DEFAULT_PATTERNS],
                "groups": None, "rule": None, "literal": False}
    if name == "curated-exclude-first":
        patterns = [dict(e, skips={f"{n}@{s}": [0] for n, s in e["instances"]})
                    for e in CURATED_PATTERNS]
        return {"slug": name, "patterns": patterns, "groups": None,
                "rule": "column_zero", "literal": False}
    if name == "site18-e4c68-prefix-markers":
        return {"slug": name, "patterns": [dict(e) for e in PREFIX_PATTERNS],
                "groups": [list(g) for g in PREFIX_GROUPS], "rule": None, "literal": False}
    raise WitnessError(f"unknown policy preset: {name}")


def score_patterns(patterns, plaintexts):
    checks, columns_total, columns_ok = [], 0, 0
    for entry in patterns:
        failed = []
        for column in range(len(entry["pattern"])):
            symbols = {plaintexts[name][start + column]
                       for name, start in entry["instances"]
                       if column not in entry["skips"].get(f"{name}@{start}", ())}
            if len(symbols) > 1:
                failed.append(column)
        columns_total += len(entry["pattern"])
        columns_ok += len(entry["pattern"]) - len(failed)
        checks.append({"key": entry["key"], "pattern": entry["pattern"],
                       "score": entry["score"], "instances": entry["instances"],
                       "skips": entry["skips"], "satisfied": not failed,
                       "failed_columns": failed,
                       "columns": len(entry["pattern"]),
                       "satisfied_columns": len(entry["pattern"]) - len(failed)})
    return checks, columns_total, columns_ok


def score_groups(groups, plaintexts):
    failed = []
    for index, group in enumerate(groups):
        if len({plaintexts[name][column] for name, column in group}) > 1:
            failed.append(index)
    return failed


# --------------------------------------------------------------------------
# Naming and output
# --------------------------------------------------------------------------
def deduce_deckstyle(candidate):
    order = "shared" if candidate["per_message"] is None else "per-message"
    heads = [row[0] for row in candidate["rows"]]
    shape = "ordered" if all(a < b for a, b in zip(heads, heads[1:])) else "shuffled"
    return f"{order}-{shape}"


def deduce_extra(candidate, policy):
    tokens = []
    if policy["rule"] == "column_zero":
        tokens.append("without-marker")
    if policy["literal"]:
        tokens.append("literal")
    meta = candidate["meta"]
    source = str(meta.get("source") or "").lower()
    if "community" in source or meta.get("table_name"):
        tokens.append("community")
    seeds = [meta.get("seed")]
    provenance = meta.get("search_provenance")
    if isinstance(provenance, dict):
        seeds.append(provenance.get("seed"))
    for seed in seeds:
        if isinstance(seed, int):
            tokens.append(f"seed{seed}")
            break
    seen, ordered = set(), []
    for token in tokens:
        if token not in seen:
            seen.add(token)
            ordered.append(token)
    return ordered


def sanitize(name):
    return re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-_") or "witness"


def content_sha(candidate):
    payload = {"operations": candidate["rows"]}
    if candidate["per_message"] is not None:
        payload["initial_decks"] = {name: candidate["per_message"][name] for name in NAMES}
    else:
        payload["initial_deck"] = candidate["initial_deck"]
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def format_witness(value, indent=0):
    """Pretty JSON with integer lists and cell lists collapsed to one line."""
    def is_cell(cell):
        return isinstance(cell, (list, tuple)) and len(cell) == 2 \
            and isinstance(cell[0], str) and isinstance(cell[1], int)

    def ints_line(values):
        return "[" + ", ".join(str(v) for v in values) + "]"

    def cells_line(cells):
        return "[" + ", ".join(f'["{c[0]}", {c[1]}]' for c in cells) + "]"

    if isinstance(value, dict):
        if not value:
            return "{}"
        parts = [f'{"  " * (indent + 1)}{json.dumps(key)}: {format_witness(item, indent + 1)}'
                 for key, item in value.items()]
        return "{\n" + ",\n".join(parts) + "\n" + "  " * indent + "}"
    if isinstance(value, (list, tuple)):
        value = list(value)
        if not value:
            return "[]"
        if all(isinstance(item, int) for item in value):
            return ints_line(value)
        if all(is_cell(item) for item in value):
            return cells_line(value)
        if all(isinstance(item, (list, tuple)) and item
               and all(is_cell(cell) for cell in item) for item in value):
            pad = "  " * (indent + 1)
            return "[\n" + ",\n".join(pad + cells_line(item) for item in value) + "\n" + "  " * indent + "]"
        parts = [format_witness(item, indent + 1) for item in value]
        pad = "  " * (indent + 1)
        return "[\n" + ",\n".join(pad + part for part in parts) + "\n" + "  " * indent + "]"
    return json.dumps(value)


def build_witness(candidate, policy, plaintexts):
    checks, columns_total, columns_ok = score_patterns(policy["patterns"], plaintexts)
    groups = policy["groups"] if policy["groups"] is not None else compile_groups(policy["patterns"])
    failed_groups = score_groups(groups, plaintexts)
    iso_ok = sum(1 for check in checks if check["satisfied"])
    eq_ok = len(groups) - len(failed_groups)
    deckstyle = deduce_deckstyle(candidate)
    extra = deduce_extra(candidate, policy)
    symbols = len(candidate["rows"])
    niceties = [deckstyle, str(symbols), str(len(checks)), str(iso_ok),
                str(len(groups)), str(eq_ok), policy["slug"]]
    if extra:
        niceties += extra
    name = "_".join(sanitize(part) for part in niceties)
    document = {
        "schema": SCHEMA,
        "name": name,
        "cipher": "ordinary GAK; permute deck, then emit top card",
        "deckstyle": deckstyle,
        "deck_size": candidate["size"],
        "alphabet_size": symbols,
    }
    if candidate["per_message"] is not None:
        document["initial_decks"] = {name_: candidate["per_message"][name_] for name_ in NAMES}
    else:
        document["initial_deck"] = candidate["initial_deck"]
    document.update({
        "operations": candidate["rows"],
        "plaintexts": {name_: plaintexts[name_] for name_ in NAMES},
        "policy": {"name": policy["slug"], "rule": policy["rule"],
                   "literal_sections": policy["literal"],
                   "patterns_total": len(checks)},
        "isomorphs": checks,
        "equality_groups": groups,
        "audit": {
            "cards": TOTAL_CARDS,
            "messages": len(NAMES),
            "replay": "verified_full_replay",
            "policy": policy["slug"],
            "isomorphs": {"total": len(checks), "satisfied": iso_ok,
                          "columns_total": columns_total, "columns_satisfied": columns_ok},
            "equality_groups": {"total": len(groups), "satisfied": eq_ok,
                                "failed": failed_groups},
            "sha256": content_sha(candidate),
            "source": candidate["path"].name,
            "source_sha256": hashlib.sha256(candidate["source_bytes"]).hexdigest(),
            "added": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        },
    })
    if extra:
        document["extra"] = extra
    return name, document


def index_entry(document, filename):
    audit = document["audit"]
    return {
        "file": filename,
        "name": document["name"],
        "deckstyle": document["deckstyle"],
        "symbols": document["alphabet_size"],
        "iso_total": audit["isomorphs"]["total"],
        "iso_ok": audit["isomorphs"]["satisfied"],
        "eq_total": audit["equality_groups"]["total"],
        "eq_ok": audit["equality_groups"]["satisfied"],
        "policy": audit["policy"],
        "cards": audit["cards"],
        "messages": audit["messages"],
        "sha256": audit["sha256"],
        "source": audit.get("source", ""),
        "added": audit.get("added", ""),
        "extra": document.get("extra", []),
    }


def rebuild_index(directory):
    entries = []
    for path in sorted(directory.glob("*.json")):
        if path.name == "index.json":
            continue
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except Exception as error:  # noqa: BLE001
            print(f"warning: skipping {path.name}: {error}", file=sys.stderr)
            continue
        if document.get("schema") != SCHEMA:
            continue
        entries.append(index_entry(document, path.name))
    entries.sort(key=lambda item: (item["symbols"], -item["iso_ok"], -item["eq_ok"], item["name"]))
    manifest = {"schema": INDEX_SCHEMA,
                "total_cards": TOTAL_CARDS,
                "messages": list(NAMES),
                "witnesses": entries}
    (directory / "index.json").write_text(format_witness(manifest) + "\n", encoding="utf-8")
    return len(entries)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------
def add_one(path, directory, force, dry_run, preset, name_override, extra_override):
    candidate = load_candidate(path)
    plaintexts = decode(candidate)
    policy = policy_from_preset(preset) if preset else detect_policy(candidate)
    name, document = build_witness(candidate, policy, plaintexts)
    if extra_override:
        tokens = [token for token in (extra_override.split("-")) if token]
        existing = document.get("extra", [])
        if existing:
            name = name.replace("_" + "-".join(existing), "")
        merged = existing + [token for token in tokens if token not in existing]
        document["extra"] = merged
        name = name + "_" + "-".join(merged)
    if name_override:
        name = sanitize(name_override)
    document["name"] = name
    audit = document["audit"]
    destination = directory / f"{name}.json"
    if destination.exists() and not force:
        try:
            existing = json.loads(destination.read_text(encoding="utf-8"))
            same = existing.get("audit", {}).get("sha256") == audit["sha256"]
        except Exception:  # noqa: BLE001
            same = False
        if same:
            print(f"already collected: {destination.name}")
            return destination, False
        name = f"{name}_{audit['sha256'][:6]}"
        document["name"] = name
        destination = directory / f"{name}.json"
    print(f"{candidate['path']}")
    print(f"  -> witnesses/{destination.name}")
    print(f"  deckstyle {document['deckstyle']}; {audit['isomorphs']['satisfied']}/"
          f"{audit['isomorphs']['total']} isomorphs; {audit['equality_groups']['satisfied']}/"
          f"{audit['equality_groups']['total']} equality groups; policy {audit['policy']}; "
          f"replay {audit['cards']}/{audit['cards']}")
    if dry_run:
        return destination, False
    destination.write_text(format_witness(document) + "\n", encoding="utf-8")
    return destination, True


def scan_candidates(directory, max_bytes):
    """Yield JSON paths that look like witness documents (cheap pre-filter)."""
    for path in sorted(Path(directory).rglob("*.json")):
        try:
            if path.stat().st_size > max_bytes:
                continue
            text = path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            continue
        if '"operations"' in text or '"permutations"' in text or text.lstrip()[:1] == "[":
            yield path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("candidates", nargs="*", type=Path,
                        help="candidate witness JSON files to add")
    parser.add_argument("--scan", action="append", type=Path, default=[],
                        help="recursively try every witness-shaped JSON under this directory "
                             "(repeatable; partials are skipped)")
    parser.add_argument("--paths-from", action="append", type=Path, default=[],
                        help="read candidate paths from a text file, one per line "
                             "(repeatable; blank lines and # comments are ignored)")
    parser.add_argument("--max-bytes", type=int, default=2_000_000,
                        help="skip scan files larger than this (default 2 MB)")
    parser.add_argument("--skip-invalid", action="store_true",
                        help="keep going when a candidate fails validation")
    parser.add_argument("--dir", type=Path, default=HERE / "witnesses",
                        help="witness directory (default: ./witnesses)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the derived file name/audit without writing")
    parser.add_argument("--force", action="store_true",
                        help="overwrite a same-name file")
    parser.add_argument("--name", help="override the derived file name (no extension)")
    parser.add_argument("--extra", help="additional extra tokens, hyphen separated")
    parser.add_argument("--policy", choices=["site18-e4c68", "curated-exclude-first",
                                             "site18-e4c68-prefix-markers"],
                        help="force a policy instead of detecting it from the candidate")
    parser.add_argument("--rebuild-index", action="store_true",
                        help="rebuild witnesses/index.json from existing files and exit")
    args = parser.parse_args(argv)

    args.dir.mkdir(parents=True, exist_ok=True)
    if args.rebuild_index or not (args.candidates or args.scan or args.paths_from):
        if not args.candidates and not args.scan and not args.paths_from and not args.rebuild_index:
            parser.print_help()
            return 0
        count = rebuild_index(args.dir)
        print(f"rebuilt {args.dir / 'index.json'} with {count} witness(es)")
        return 0

    paths = list(args.candidates)
    for directory in args.scan:
        paths.extend(scan_candidates(directory, args.max_bytes))
    for listing in args.paths_from:
        for line in listing.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                paths.append(Path(line))

    added = 0
    refused = 0
    for path in paths:
        if not path.exists():
            if args.skip_invalid:
                refused += 1
                continue
            raise SystemExit(f"no such file: {path}")
        try:
            _, wrote = add_one(path, args.dir, args.force, args.dry_run,
                               args.policy, args.name, args.extra)
        except WitnessError as error:
            if args.skip_invalid:
                refused += 1
                continue
            raise SystemExit(f"refused {path}: {error}") from error
        added += wrote
    if refused:
        print(f"skipped {refused} non-witness or partial file(s)")
    if not args.dry_run:
        count = rebuild_index(args.dir)
        print(f"wrote {added} witness(es); index has {count} entr{'y' if count == 1 else 'ies'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
