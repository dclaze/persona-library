"""Build a public demo from fictional inputs and a local, sanitized model receipt."""
import argparse
import json
from pathlib import Path
from persona_lab.benchmark import Frequency, SegmentFrequency, Uniform, dataset_sha256, evaluate, load_jsonl

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--mlx-report', help='Report from the local MLX benchmark; model path is never copied')
    parser.add_argument('--adapter-report', help='Report from the local adapter benchmark; adapter path is never copied')
    parser.add_argument('--model-label', default='Local language model')
    args=parser.parse_args()
    data_path=Path('examples/synthetic_events.jsonl')
    rows=load_jsonl(data_path)
    if {r['evidence_kind'] for r in rows} != {'synthetic'}:
        raise ValueError('The public demo may contain synthetic fixtures only.')
    def summary(report, label):
        return {'label':label,'accuracy':report['accuracy'],'log_loss':report['log_loss'],'brier':report['brier'],
                'participants':report['test_participants'],'events':report['test_events']}
    reports=[summary(evaluate(rows,Uniform()),'Uniform baseline'),summary(evaluate(rows,Frequency(rows)),'Pooled frequency'),summary(evaluate(rows,SegmentFrequency(rows)),'Persona frequency')]
    if args.mlx_report:
        model=json.loads(Path(args.mlx_report).read_text())
        if model.get('dataset_sha256')!=dataset_sha256(data_path) or model.get('evidence_kind')!='synthetic' or model.get('policy')!='mlx_local_lm':
            raise ValueError('The model report must match the current synthetic dataset.')
        reports.append(summary(model,args.model_label))
    if args.adapter_report:
        model=json.loads(Path(args.adapter_report).read_text())
        if model.get('dataset_sha256')!=dataset_sha256(data_path) or model.get('evidence_kind')!='synthetic' or model.get('policy')!='mlx_local_lm':
            raise ValueError('The adapter report must match the current synthetic dataset.')
        reports.append(summary(model,'Qwen3 + 10-step LoRA'))
    payload={'personas':json.loads(Path('examples/personas.json').read_text()), 'events':rows,
             'reports':reports,'dataset_sha256':dataset_sha256(data_path),
             'notice':'All example people and observations are invented. Scores do not measure human fidelity.'}
    Path('docs/demo-data.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('Built docs/demo-data.json from synthetic examples only.')
if __name__=='__main__': main()
