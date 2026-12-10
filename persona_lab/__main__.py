import argparse
import json
import sys
from pathlib import Path
from .benchmark import Frequency, RecordedPredictions, SegmentFrequency, Uniform, dataset_sha256, evaluate, load_jsonl
from .sandbox import run as run_sandbox
from .sources import import_sources

def personas(path):
    records = json.loads(Path(path).read_text(encoding='utf-8'))
    result = {x['id']:x for x in records}
    if len(result) != len(records): raise ValueError('Duplicate persona IDs.')
    return result

def main(argv=None):
    p=argparse.ArgumentParser(description='Evaluate persona behavior; synthetic examples do not establish real-world fidelity.')
    sub=p.add_subparsers(dest='command',required=True)
    bench=sub.add_parser('benchmark',help='Evaluate predictions on held-out participants')
    bench.add_argument('--data',default='examples/synthetic_events.jsonl')
    bench.add_argument('--policy',choices=['uniform','frequency','segment','mlx','predictions'],default='segment')
    bench.add_argument('--predictions',help='JSONL of event_id and probabilities for every test event')
    bench.add_argument('--personas',default='examples/personas.json')
    bench.add_argument('--model',help='Path to a local MLX model directory; required for mlx')
    bench.add_argument('--adapter',help='Optional local MLX LoRA adapter directory')
    bench.add_argument('--holdout',choices=['people','scenarios'],default='people')
    bench.add_argument('--seed',type=int,default=42)
    bench.add_argument('--output',help='Optional report path; use a private directory for human data')
    sim=sub.add_parser('simulate',help='Run an offline fictional store trace')
    sim.add_argument('--persona',default='careful-comparer')
    sim.add_argument('--personas',default='examples/personas.json')
    sim.add_argument('--policy',choices=['uniform','frequency','segment','mlx'],default='segment')
    sim.add_argument('--data',default='examples/synthetic_events.jsonl')
    sim.add_argument('--model')
    sim.add_argument('--adapter')
    train=sub.add_parser('export-training',help='Export train and validation examples, never test examples')
    train.add_argument('--data',default='examples/synthetic_events.jsonl')
    train.add_argument('--personas',default='examples/personas.json')
    train.add_argument('--output',required=True,help='New private output directory')
    collect=sub.add_parser('collect',help='Fetch one explicitly approved public HTTPS page into a private file')
    collect.add_argument('url')
    collect.add_argument('--allow-domain',required=True)
    collect.add_argument('--access-basis',required=True)
    collect.add_argument('--reuse-basis',required=True)
    collect.add_argument('--output',required=True)
    source=sub.add_parser('inspect-sources',help='Check provenance metadata without collecting the web')
    source.add_argument('path')
    args=p.parse_args(argv)
    if args.command=='collect':
        from .collect import collect
        result=collect(args.url,args.allow_domain,args.access_basis,args.reuse_basis,args.output)
    elif args.command=='inspect-sources': result=import_sources(args.path)
    elif args.command=='export-training':
        from .training import export_training
        result=export_training(args.data,args.personas,args.output)
    else:
        rows=load_jsonl(args.data)
        profiles=personas(args.personas)
        if args.policy=='uniform': policy=Uniform()
        elif args.policy=='frequency': policy=Frequency(rows)
        elif args.policy=='segment': policy=SegmentFrequency(rows)
        elif args.policy=='predictions':
            if not args.predictions: p.error('--predictions is required for --policy predictions')
            policy=RecordedPredictions(args.predictions,rows)
        else:
            if not args.model: p.error('--model is required for --policy mlx')
            from .model import MLXPolicy
            policy=MLXPolicy(args.model,profiles,adapter_path=args.adapter)
        if args.command=='benchmark':
            result=evaluate(rows,policy,seed=args.seed,holdout=args.holdout)
            result['dataset_sha256']=dataset_sha256(args.data)
            result['seed']=args.seed
            result['model_identifier']=args.model if args.policy=='mlx' else policy.name
            result['adapter_identifier']=args.adapter if args.policy=='mlx' else None
        else:
            if args.persona not in profiles: raise ValueError('Unknown persona.')
            result=run_sandbox(args.persona,policy)
    text=json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n'
    if args.command=='benchmark' and args.output:
        path=Path(args.output);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text,encoding='utf-8')
        print(f'Report written to {path}')
    else: print(text,end='')

if __name__=='__main__':
    try: main()
    except (ValueError, RuntimeError, OSError) as e:
        print(f'Error: {e}',file=sys.stderr);sys.exit(2)
