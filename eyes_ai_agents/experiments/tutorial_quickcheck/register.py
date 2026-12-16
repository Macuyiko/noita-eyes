import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((P/'assets.json').read_text());c=json.loads((P/'comparison.json').read_text());assert m['entries']==14745 and c['lower_identical_region']==[138,408,182,429] and c['comparison_sha256']==sha(P/'comparison.png')
for entry in m['selected']:assert sha(Path(entry['local']))==entry['sha256']
for name,h in c['source_files'].items():assert sha(P/'assets/data/biome_impl/mountain'/name)==h
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N194'
scope='Smallad-hoc ASSETcheck/userlowweighttutorialhint/currentinstalledWAK14745entryclearindex/boundedliteralrefs/NOgame-settings-edits. MountainHallGamepadConnected choosespairedbackgrounds/spawn_f choosescontrols_f vscontrols_stickpress; fixedFparticlePNG. Nativepairedlower44x21pixelregionidentical(138,408,182,429), uppercontroliconchanges. WeakensfixedFcrib; rebindingnotreliabletestoffixedimage. NOTcarvingmeaning-decorativeproof/Rubedo000test/cipherexclusion-key-language-solution. Discordimageinaccessible/notverified; installedassetsnotauthenticatedhistoricalcreator. Full1036corpusunchanged/nocipherfit-statistics. WAKSHA256'+m['source_sha256']+';ComparisonReceiptSHA256'+sha(P/'comparison.json')+'.'
row=['N195','Light tutorial keyboard/controller artwork and control-prompt inspection','OBSERVED',scope,'experiments/tutorial_quickcheck/NOTES.md','Independent evidence for a specific glyph rule or Rubedo framing; not a nearby control prompt as established plaintext, static F as binding-sensitive, paired art as decorative-intent proof or this small source check as cipher solution.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Recorded small N195 control-artwork check; no decipherment claim.')
