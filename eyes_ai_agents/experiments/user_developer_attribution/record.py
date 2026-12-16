"""Record user-retrieved text without promoting it to a cipher constraint."""
import csv
from datetime import datetime,timezone
import hashlib
import io
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
text=(HERE/'message.txt').read_text(encoding='utf-8');assert 'while Olli made the fungal shift and Petri did the eye symbol stuff' in text
url='https://discord.com/channels/453998283174576133/626180507323072512/827647292805742683';message_id=827647292805742683;milliseconds=(message_id>>22)+1420070400000;decoded=datetime.fromtimestamp(milliseconds/1000,timezone.utc).isoformat(timespec='milliseconds')
receipt=dict(record='N108',source_kind='USER_RETRIEVED_TRANSCRIPT_IN_CONVERSATION',message_url=url,message_id=str(message_id),displayed_author_role_date='NollaArvi; Noita Developers; 4/2/21, 10:54 PM',message_text='while Olli made the fungal shift and Petri did the eye symbol stuff',snowflake_utc=decoded,
    timestamp_scope='Identifier decoding only; does not authenticate message text/account/role or establish displayed timezone/date locale.',
    inspected_by_agent='User reply text only; original Discord UI/API not independently viewed.',surrounding_context='Not yet supplied; targeted follow-up pending.',
    interpretation='Reported Arvi statement attributes eye symbol work to Petri; whether this means cipher design, rendering, or both is unspecified.',
    not_established=['cipher mechanism','key','language','plaintext','precise puzzle-author role','independent account/role authentication'],
    one_source_chain='Same linked message as N51C03/C04, now with user-retrieved transcription; not an independent developer confirmation.',
    hashes={'message.txt':sha(HERE/'message.txt'),'record.py':sha(__file__)},corpus_sha256=sha(ROOT/'data/corpus.json'),actual_fits=0,solution_claim=False)
assert receipt['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
with (HERE/'receipt.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2,ensure_ascii=False)
print('N108 user transcript recorded; identifier UTC',decoded,'no cipher constraint promoted.')
