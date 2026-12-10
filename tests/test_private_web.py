import http.client
import json
import threading
import unittest
from persona_lab.web import Server, Engine

class FakePolicy:
    def probabilities(self,row):return {c:1/len(row['choices']) for c in row['choices']}
class FakeEngine:
    profiles={'demo':{'id':'demo','name':'Example','description':'Invented','goal':'Explore'}}
    def chat(self,payload):return {'response':'fictional reply','persona':'Example','mode':'base','note':'fictional'}
    def predict(self,payload):return {'choice':'one','probabilities':{'one':.5,'two':.5},'persona':'Example','mode':'base','note':'fictional'}

class PrivateWebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=Server(('127.0.0.1',0),FakeEngine(),['127.0.0.1'])
        cls.port=cls.server.server_address[1]
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls):cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def request(self,method,path,body=None,origin=None,host=None):
        h={'Host':host or f'127.0.0.1:{self.port}'}
        if origin:h['Origin']=origin
        if body is not None:h['Content-Type']='application/json';body=json.dumps(body)
        c=http.client.HTTPConnection('127.0.0.1',self.port,timeout=3);c.request(method,path,body,h);r=c.getresponse();data=r.read();c.close();return r.status,data
    def test_static_and_personas_load(self):
        status,body=self.request('GET','/');self.assertEqual(status,200);self.assertIn(b'PRIVATE PERSONA STUDIO',body)
        status,body=self.request('GET','/api/personas');self.assertEqual(status,200);self.assertEqual(json.loads(body)['personas'][0]['id'],'demo')
    def test_rejects_untrusted_host_and_origin(self):
        self.assertEqual(self.request('GET','/',host='evil.example:80')[0],400)
        self.assertEqual(self.request('POST','/api/chat',{},origin='https://evil.example')[0],403)
    def test_same_origin_request_reaches_engine(self):
        status,body=self.request('POST','/api/chat',{'question':'hello'},origin=f'http://127.0.0.1:{self.port}')
        self.assertEqual(status,200);self.assertEqual(json.loads(body)['response'],'fictional reply')
    def test_unknown_files_are_not_served(self):
        self.assertEqual(self.request('GET','/../README.md')[0],404)
    def test_predict_input_validation(self):
        e=Engine('/nonexistent','/nonexistent');e.get_policy=lambda mode:FakePolicy()
        with self.assertRaises(ValueError):e.predict({'persona':'review-reader','observation':'ok','choices':['x','x']})
        with self.assertRaises(ValueError):e.predict({'persona':'review-reader','observation':'ok','choices':['x',' x ']})
        with self.assertRaises(ValueError):e.predict({'persona':[],'observation':'ok','choices':['x','y']})
        result=e.predict({'persona':'review-reader','observation':'ok','choices':['x','y'],'mode':'base'})
        self.assertEqual(result['choice'],'x');self.assertEqual(result['probabilities'],{'x':.5,'y':.5})
if __name__=='__main__':unittest.main()
