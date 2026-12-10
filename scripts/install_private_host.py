"""Install the private host as a per-user macOS LaunchAgent; no tunnel is created."""
import argparse
import os
from pathlib import Path
import plistlib
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--model',required=True,help='Existing local base model directory')
p.add_argument('--python',default=sys.executable,help='Python interpreter with mlx-lm installed')
p.add_argument('--adapter',default=str(root/'models/synthetic-adapter'))
p.add_argument('--port',type=int,default=18772)
p.add_argument('--allowed-host',default='')
p.add_argument('--accelerator-lock',default='')
a=p.parse_args()
if sys.platform!='darwin':raise SystemExit('The LaunchAgent installer requires macOS.')
if not Path(a.model).is_dir() or not Path(a.adapter).is_dir() or not Path(a.python).is_file():raise SystemExit('Supply existing model, adapter and Python paths.')
if not 1024<=a.port<=65535:raise SystemExit('Choose an unprivileged port.')
label='org.personaresearch.private-host'
plist=Path.home()/'Library/LaunchAgents'/f'{label}.plist'
if plist.exists():
    previous=plistlib.loads(plist.read_bytes())
    if previous.get('WorkingDirectory')!=str(root):raise SystemExit('Existing host belongs to a different checkout; preserving it.')
    subprocess.run(['launchctl','bootout',f'gui/{os.getuid()}',str(plist)],check=False,capture_output=True)
logs=Path.home()/'.local/share/persona-research-lab'
logs.mkdir(parents=True,exist_ok=True,mode=0o700)
env={'PERSONA_MODEL_PATH':str(Path(a.model).resolve()),'PERSONA_ADAPTER_PATH':str(Path(a.adapter).resolve()),'PYTHONUNBUFFERED':'1'}
if a.allowed_host:env['PERSONA_ALLOWED_HOST']=a.allowed_host
if a.accelerator_lock:env['PERSONA_ACCELERATOR_LOCK']=a.accelerator_lock
settings={'Label':label,'ProgramArguments':[os.path.abspath(os.path.expanduser(a.python)),'-m','persona_lab.web','--port',str(a.port)],
    'WorkingDirectory':str(root),'RunAtLoad':True,'KeepAlive':True,'EnvironmentVariables':env,
    'StandardOutPath':str(logs/'host.log'),'StandardErrorPath':str(logs/'host-error.log')}
plist.parent.mkdir(parents=True,exist_ok=True)
plist.write_bytes(plistlib.dumps(settings));plist.chmod(0o600)
subprocess.run(['launchctl','bootstrap',f'gui/{os.getuid()}',str(plist)],check=True)
print(f'Private host started on 127.0.0.1:{a.port}.')
