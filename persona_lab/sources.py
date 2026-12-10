"""Validate provenance for intentionally collected material without bundling private text."""
import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse

def import_sources(path):
    rows = []
    for line_no, line in enumerate(Path(path).read_text(encoding='utf-8').splitlines(), 1):
        if not line.strip(): continue
        record = json.loads(line)
        for key in ('url', 'collected_at', 'access_basis', 'reuse_basis', 'text'):
            if not isinstance(record.get(key), str) or not record[key].strip():
                raise ValueError(f'Line {line_no}: missing {key}.')
        u = urlparse(record['url'])
        if u.scheme != 'https' or not u.netloc or u.username or u.password:
            raise ValueError(f'Line {line_no}: source must be a public HTTPS URL without credentials.')
        # A provenance assertion is not proof of permission, consent, or lawful use.
        if record['access_basis'] == 'unknown' or record['reuse_basis'] == 'unknown':
            raise ValueError(f'Line {line_no}: document the access and reuse basis before import.')
        raw = record['text'].encode('utf-8')
        rows.append({'url':record['url'], 'collected_at':record['collected_at'],
            'access_basis':record['access_basis'], 'reuse_basis':record['reuse_basis'],
            'sha256':hashlib.sha256(raw).hexdigest(), 'bytes':len(raw)})
    if not rows: raise ValueError('No source records provided.')
    return {'sources':rows, 'note':'Metadata only; claims about access and reuse require independent review. Raw text is not reproduced.'}
