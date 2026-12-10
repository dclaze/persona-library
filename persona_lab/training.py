"""Export participant-separated supervised examples for optional local training."""
import json
import os
from pathlib import Path
from .benchmark import dataset_sha256, load_jsonl, validate
from .model import build_messages

def export_training(data_path, persona_path, output_path):
    rows=load_jsonl(data_path)
    meta=validate(rows)
    profiles=json.loads(Path(persona_path).read_text(encoding='utf-8'))
    personas={p['id']:p for p in profiles}
    if len(personas) != len(profiles): raise ValueError('Duplicate persona IDs.')
    collections={'train':[],'valid':[]}
    for row in rows:
        if row['split']=='test': continue
        if row['persona_id'] not in personas: raise ValueError('Missing persona profile.')
        messages=build_messages(row,personas[row['persona_id']])
        messages.append({'role':'assistant','content':row['observed_action']})
        collections['train' if row['split']=='train' else 'valid'].append({'messages':messages})
    if not collections['valid']: raise ValueError('A separate validation split is required.')
    directory=Path(output_path)
    directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    for name, samples in collections.items():
        path=directory/f'{name}.jsonl'
        with path.open('x',encoding='utf-8') as f:
            for sample in samples: f.write(json.dumps(sample,ensure_ascii=False)+'\n')
        os.chmod(path,0o600)
    result={'input_dataset_sha256':dataset_sha256(data_path), 'evidence_kind':meta['evidence_kind'],
            'train_examples':len(collections['train']),'validation_examples':len(collections['valid']),
            'test_examples_exported':0,'note':'Keep real examples and adapters private unless you have explicit rights to publish them.'}
    manifest=directory/'manifest.json'
    manifest.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    os.chmod(manifest,0o600)
    return result
