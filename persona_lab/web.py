"""Private, local-model demo server. Bind to loopback; use a private tunnel."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import argparse
import fcntl
import json
import os
import threading

ROOT=Path(__file__).resolve().parents[1]
PUBLIC=ROOT/'private_web'

class Engine:
    def __init__(self,model_path,adapter_path,lock_path=None):
        self.model_path=model_path
        self.adapter_path=adapter_path
        self.lock_path=lock_path
        self.mutex=threading.Lock()
        self.current=None
        self.policy=None
        self.profiles={p['id']:p for p in json.loads((ROOT/'examples/personas.json').read_text())}
    @contextmanager
    def exclusive(self):
        if not self.mutex.acquire(blocking=False): raise RuntimeError('The local model is busy. Try again shortly.')
        lock=None
        try:
            if self.lock_path:
                lock=open(self.lock_path,'a')
                try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                except BlockingIOError: raise RuntimeError('Another local model job is running. Try again when it finishes.')
            yield
        finally:
            if lock: lock.close()
            self.mutex.release()
    def get_policy(self,mode):
        if self.current != mode:
            from .model import MLXPolicy
            self.policy=None
            self.current=None
            self.policy=MLXPolicy(self.model_path,self.profiles,adapter_path=self.adapter_path if mode=='adapter' else None)
            self.current=mode
        return self.policy
    def predict(self,payload):
        pid=payload.get('persona'); mode=payload.get('mode','adapter'); text=payload.get('observation'); choices=payload.get('choices')
        if not isinstance(pid,str) or not isinstance(mode,str) or pid not in self.profiles or mode not in ('base','adapter'):raise ValueError('Choose an available persona and model.')
        if not isinstance(text,str) or not 1<=len(text.strip())<=1600:raise ValueError('Describe the situation in 1 to 1600 characters.')
        if not isinstance(choices,list) or not 2<=len(choices)<=6 or any(not isinstance(c,str) or not 1<=len(c.strip())<=80 for c in choices) or len({c.strip() for c in choices})!=len(choices):
            raise ValueError('Enter two to six distinct choices, each up to 80 characters.')
        with self.exclusive():
            policy=self.get_policy(mode)
            probs=policy.probabilities({'persona_id':pid,'observation':text,'choices':choices})
        from .benchmark import check_probs
        check_probs(choices,probs)
        return {'persona':self.profiles[pid]['name'],'mode':mode,'probabilities':probs,'choice':max(choices,key=lambda c:probs[c]),'note':'Relative model scores; not calibrated probabilities or a prediction of a real person.'}
    def chat(self,payload):
        pid=payload.get('persona'); mode=payload.get('mode','base'); question=payload.get('question')
        if not isinstance(pid,str) or not isinstance(mode,str) or pid not in self.profiles or mode not in ('base','adapter'):raise ValueError('Choose an available persona and model.')
        if not isinstance(question,str) or not 1<=len(question.strip())<=2000:raise ValueError('Enter a question of 1 to 2000 characters.')
        with self.exclusive():
            policy=self.get_policy(mode)
            from mlx_lm import generate
            from mlx_lm.sample_utils import make_sampler
            profile=self.profiles[pid]
            messages=[{'role':'system','content':'Role-play a fictional example user. Do not claim to be a real person. Answer in one or two concise sentences. Profile: '+profile['description']+' Goal: '+profile['goal']}, {'role':'user','content':question}]
            prompt=policy.tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True,enable_thinking=False)
            reply=generate(policy.model,policy.tokenizer,prompt=prompt,max_tokens=200,sampler=make_sampler(temp=0.7),verbose=False)
        return {'persona':profile['name'],'mode':mode,'response':reply,'note':'Fictional local model output. The adapter was trained on next-action choices, not conversational fidelity.'}

class Server(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self,address,engine,allowed_hosts):
        super().__init__(address,Handler)
        self.engine=engine
        self.allowed_hosts=set(allowed_hosts)

class Handler(BaseHTTPRequestHandler):
    server_version='PersonaLab'
    def log_message(self,fmt,*args): pass
    def authorized_host(self):
        host=self.headers.get('Host','')
        try:
            parsed=urlsplit('http://'+host)
            return parsed.hostname in self.server.allowed_hosts and parsed.username is None and parsed.password is None and parsed.port is not None
        except ValueError:return False
    def headers_common(self,mime,length,status=200):
        self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(length))
        self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'")
        self.end_headers()
    def json_response(self,status,payload):
        body=json.dumps(payload,ensure_ascii=False,allow_nan=False).encode();self.headers_common('application/json; charset=utf-8',len(body),status);self.wfile.write(body)
    def do_GET(self):
        if not self.authorized_host():return self.json_response(400,{'error':'Unrecognized host.'})
        path=urlsplit(self.path).path
        if path=='/api/personas':return self.json_response(200,{'personas':list(self.server.engine.profiles.values())})
        files={'/':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','text/javascript; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8'),'/favicon.svg':('favicon.svg','image/svg+xml')}
        if path not in files:return self.json_response(404,{'error':'Not found.'})
        file,mime=files[path];body=(PUBLIC/file).read_bytes();self.headers_common(mime,len(body));self.wfile.write(body)
    def do_POST(self):
        if not self.authorized_host():return self.json_response(400,{'error':'Unrecognized host.'})
        origin=self.headers.get('Origin')
        if origin and origin!='http://'+self.headers.get('Host',''):return self.json_response(403,{'error':'Cross-origin requests are not allowed.'})
        if self.path not in ('/api/chat','/api/predict'):return self.json_response(404,{'error':'Not found.'})
        try:
            size=int(self.headers.get('Content-Length','0'))
            if size<=0 or size>8192 or self.headers.get('Content-Type','').split(';')[0].lower()!='application/json':raise ValueError('Invalid request.')
            payload=json.loads(self.rfile.read(size))
            if not isinstance(payload,dict):raise ValueError('Invalid request.')
            result=self.server.engine.chat(payload) if self.path=='/api/chat' else self.server.engine.predict(payload)
            self.json_response(200,result)
        except (ValueError, json.JSONDecodeError) as e:self.json_response(400,{'error':str(e)})
        except RuntimeError as e:self.json_response(409,{'error':str(e)})
        except Exception:self.json_response(500,{'error':'The local model could not complete this request. Check the host logs.'})

def main():
    parser=argparse.ArgumentParser(description='Run a private persona model on this machine.')
    parser.add_argument('--port',type=int,default=18772)
    args=parser.parse_args()
    model=os.environ.get('PERSONA_MODEL_PATH','');adapter=os.environ.get('PERSONA_ADAPTER_PATH',str(ROOT/'models/synthetic-adapter'))
    if not Path(model).is_dir() or not Path(adapter).is_dir():raise SystemExit('Set PERSONA_MODEL_PATH to an existing local model and PERSONA_ADAPTER_PATH to a local adapter.')
    remote=os.environ.get('PERSONA_ALLOWED_HOST','')
    allowed=['localhost','127.0.0.1']+([remote] if remote else [])
    server=Server(('127.0.0.1',args.port),Engine(model,adapter,os.environ.get('PERSONA_ACCELERATOR_LOCK')),allowed)
    print(f'Private persona host listening on 127.0.0.1:{args.port}',flush=True)
    server.serve_forever()
if __name__=='__main__':main()
