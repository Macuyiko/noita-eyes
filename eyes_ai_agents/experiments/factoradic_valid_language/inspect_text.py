"""Inspect all frozen actual outputs without changing key, text, or selection."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
for mode in ['en_space','en_letters','fi_space','fi_letters']:
    result=json.loads((HERE/'results'/mode/'actual/result.json').read_text(encoding='utf-8'))
    print(mode,'FROZENKEY',result['fit']['key_sha256'])
    for name,text in result['evaluation']['frozen_body_text'].items():print(name+': '+text)
