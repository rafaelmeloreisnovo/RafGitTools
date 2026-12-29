#!/usr/bin/env python3
"""Loopback-only console. Private local receipts; local model is text-only."""
import argparse, hashlib, hmac, http.server, json, pathlib, re, secrets, urllib.request
from supabase_session import owner_state
MAX=65536
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def canonical(o): return json.dumps(o,sort_keys=True,separators=(',',':')).encode()
def receipt_rows(state):
    rows=[]; bad=0
    for p in sorted(state.glob('*.json'))[-40:]:
        try:
            if p.is_symlink() or not p.is_file(): raise ValueError()
            with p.open('rb') as f: raw=f.read(32769)
            if len(raw)>32768: raise ValueError()
            r=json.loads(raw); v=r['payload']
            if not hmac.compare_digest(hashlib.sha256(canonical(v)).hexdigest(),r['payload_sha256']): raise ValueError()
            row={k:v[k] for k in ('job','machine','samples','dense_median_ns','sparse_median_ns','state','claim_allowed')}
            row['strategy_labels']=v.get('strategy_labels',['dense','sparse']);rows.append(row)
        except (OSError,ValueError,KeyError,TypeError): bad+=1
    return {'receipts':rows,'invalid':bad}

def local_chat(port,model,prompt):
    if not 1<=port<=65535 or not re.fullmatch(r'[A-Za-z0-9._:/-]{1,128}',model): raise ValueError('MODEL_CONFIG')
    if not isinstance(prompt,str) or not 1<=len(prompt.encode())<=8192: raise ValueError('PROMPT_SIZE')
    if re.search(r'(?i)(sb_secret_|sk-proj-|-----BEGIN [A-Z ]*PRIVATE KEY-----|bearer\s+[A-Za-z0-9._-]{16,})',prompt): raise ValueError('CREDENTIAL_PATTERN')
    body=canonical({'model':model,'stream':False,'max_tokens':512,'messages':[{'role':'system','content':'Text-only assistant. No tools, execution or claims of hardware evidence. Do not request credentials.'},{'role':'user','content':prompt}]})
    req=urllib.request.Request(f'http://127.0.0.1:{port}/v1/chat/completions',data=body,headers={'Content-Type':'application/json'},method='POST')
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    with op.open(req,timeout=60) as response: raw=response.read(MAX+1)
    if len(raw)>MAX: raise ValueError('MODEL_SIZE')
    out=json.loads(raw)['choices'][0]['message']['content']
    if not isinstance(out,str) or not out.strip(): raise ValueError('MODEL_RESPONSE')
    return out

def make_server(state,port,model_port=None,model=None):
    token=secrets.token_urlsafe(32); html=pathlib.Path(__file__).with_name('lab_console.html').read_bytes()
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def respond(self,status,data,kind='application/json'):
            if not isinstance(data,bytes): data=canonical(data)
            self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'");self.end_headers();self.wfile.write(data)
        def allowed(self):
            return self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}'
        def auth(self):
            return self.allowed() and hmac.compare_digest(self.headers.get('Authorization',''), 'Bearer '+token)
        def do_GET(self):
            if not self.allowed():return self.respond(403,{'error':'HOST'})
            if self.path=='/':return self.respond(200,html,'text/html; charset=utf-8')
            if not self.auth():return self.respond(401,{'error':'AUTH'})
            if self.path=='/receipts':return self.respond(200,receipt_rows(state))
            self.respond(404,{'error':'PATH'})
        def do_POST(self):
            if not self.auth() or self.headers.get('Origin')!=f'http://127.0.0.1:{self.server.server_port}':return self.respond(403,{'error':'AUTH_ORIGIN'})
            if self.path!='/chat':return self.respond(404,{'error':'PATH'})
            if model_port is None:return self.respond(503,{'error':'LOCAL_MODEL_NOT_CONFIGURED'})
            try:
                n=int(self.headers.get('Content-Length','0'))
                if not 1<=n<=16384:raise ValueError('REQUEST_SIZE')
                self.connection.settimeout(5);d=json.loads(self.rfile.read(n))
                if type(d)!=dict or set(d)!={'prompt'}:raise ValueError('FIELDS')
                self.respond(200,{'answer':local_chat(model_port,model,d['prompt']),'state':'TEXT_ONLY','claim_allowed':False})
            except Exception:self.respond(400,{'error':'LOCAL_MODEL_OR_REQUEST_FAILED'})
    server=http.server.HTTPServer(('127.0.0.1',port),Handler);return server,token

def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);p.add_argument('--model-port',type=int);p.add_argument('--model');p.add_argument('--owner');a=p.parse_args()
    if (a.model_port is None)!=(a.model is None):p.error('model and model-port must be paired')
    state=owner_state(a.owner) if a.owner else pathlib.Path.home()/'.local/state/rafbenchmark';s,t=make_server(state,a.port,a.model_port,a.model)
    print(f'http://127.0.0.1:{s.server_port}/#{t}',flush=True)
    try:s.serve_forever()
    except KeyboardInterrupt:pass
    finally:s.server_close()
if __name__=='__main__':main()
