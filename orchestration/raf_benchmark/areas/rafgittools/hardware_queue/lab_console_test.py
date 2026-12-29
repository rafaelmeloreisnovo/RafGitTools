import hashlib,http.server,json,pathlib,tempfile,threading,urllib.request,urllib.error
import lab_console as c
class Model(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_POST(self):
        body=json.loads(self.rfile.read(int(self.headers['Content-Length'])));assert self.path=='/v1/chat/completions' and body['max_tokens']==512
        b=json.dumps({'choices':[{'message':{'content':'synthetic answer'}}]}).encode();self.send_response(200);self.end_headers();self.wfile.write(b)
def start(s):threading.Thread(target=s.serve_forever,daemon=True).start()
with tempfile.TemporaryDirectory() as td:
    state=pathlib.Path(td);p=dict(job={'job_id':'SYNTHETIC'},machine='host',samples=[],dense_median_ns=1,sparse_median_ns=1,state='PASS_SCOPED_SYNTHETIC',claim_allowed=False);(state/'ok.json').write_bytes(c.canonical(dict(payload=p,payload_sha256=hashlib.sha256(c.canonical(p)).hexdigest())));(state/'bad.json').write_text('{}')
    model=http.server.HTTPServer(('127.0.0.1',0),Model);start(model);s,t=c.make_server(state,0,model.server_port,'mock-model');start(s);base=f'http://127.0.0.1:{s.server_port}'
    def call(path,token=t,origin=base,body=None,host=None):
        h={'Authorization':'Bearer '+token,'Origin':origin};h.update({'Host':host} if host else {});req=urllib.request.Request(base+path,data=None if body is None else c.canonical(body),headers=h);op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            with op.open(req,timeout=3) as r:return r.status,r.read()
        except urllib.error.HTTPError as e:return e.code,e.read()
    assert call('/')[0]==200
    assert call('/receipts','wrong')[0]==401
    assert call('/receipts',host='evil.example')[0]==403
    r=json.loads(call('/receipts')[1]);assert len(r['receipts'])==1 and r['invalid']==1
    assert call('/chat',origin='http://evil.example',body={'prompt':'test'})[0]==403
    assert json.loads(call('/chat',body={'prompt':'test'})[1])['answer']=='synthetic answer'
    assert call('/chat',body={'prompt':'test','command':'anything'})[0]==400
    assert call('/chat',body={'prompt':'sb_secret_test'})[0]==400
    assert call('/run',body={'prompt':'test'})[0]==404
    s.shutdown();model.shutdown();s.server_close();model.server_close()
print('PASS_SCOPED: 9 loopback HTTP cases; synthetic model, receipt hash and origin checks')
