import json
import unittest
from pathlib import Path
from persona_lab.benchmark import SegmentFrequency, dataset_sha256, evaluate, load_jsonl

ROOT=Path(__file__).parents[1]
class PublicDemoTests(unittest.TestCase):
    def test_demo_contains_only_current_synthetic_fixtures(self):
        data=json.loads((ROOT/'docs/demo-data.json').read_text(encoding='utf-8'))
        events=load_jsonl(ROOT/'examples/synthetic_events.jsonl')
        self.assertEqual(data['events'],events)
        self.assertEqual({r['evidence_kind'] for r in events},{'synthetic'})
        self.assertEqual(data['dataset_sha256'],dataset_sha256(ROOT/'examples/synthetic_events.jsonl'))
        actual=evaluate(events,SegmentFrequency(events),bootstraps=0)
        row=next(r for r in data['reports'] if r['label']=='Persona frequency')
        self.assertEqual(row['accuracy'],actual['accuracy'])
        self.assertEqual(row['events'],actual['test_events'])
        self.assertNotIn('model_identifier',json.dumps(data))
        self.assertNotIn('adapter_identifier',json.dumps(data))
if __name__=='__main__': unittest.main()
