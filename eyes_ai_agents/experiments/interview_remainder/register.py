import csv
import hashlib
import io
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
ledger = ROOT / 'ledger.csv'
before = ledger.read_bytes()
rows = list(csv.DictReader(io.StringIO(before.decode('utf8'))))
assert rows[-1]['id'] == 'N196' and not any(r['id'] == 'N197' for r in rows)
digest = hashlib.sha256((P / 'audit.json').read_bytes()).hexdigest()
stream = io.StringIO(newline='')
csv.writer(stream).writerow([
    'N197', 'Complete cached interview machine-text remainder review', 'OBSERVED',
    'N178 source25 cached ASR blocks/1324segments: prior708 plus all616unread/10824words and38boundaryneighbors in7completebundles. No explicit Eyes mechanism-key-language-construction reference identified; ZERO admitted cipher constraints. Fullmachine-text review only/NO auditory-speaker-authentication/source-absence-proof/cipher-exclusion-solution. Independent original-block reconstruction/hash/context/complement/bundle checks PASS; software cannot verify actual reading or ASR truth. No download-ASR-cipherfit-nativecalls; full1036solecorpus unchanged/allpreviouslyexposed. AuditSHA256' + digest + '.',
    'experiments/interview_remainder/RESULTS.md',
    'A separately justified source or calibrated inference; not generic game-design wording as Eyes recipe or ASR absence as proof of absent speech.'
])
ledger.write_bytes(before + stream.getvalue().encode('utf8'))
manifest = ROOT / 'SHA256SUMS.txt'
lines = manifest.read_text(encoding='utf8').splitlines()
assert sum(line.split('  ', 1)[1] == 'ledger.csv' for line in lines) == 1
lines = [hashlib.sha256(ledger.read_bytes()).hexdigest() + '  ledger.csv'
         if line.split('  ', 1)[1] == 'ledger.csv' else line for line in lines]
manifest.write_text('\n'.join(lines) + '\n', encoding='utf8')
print('Registered N197; only ledger manifest pin changed.')
