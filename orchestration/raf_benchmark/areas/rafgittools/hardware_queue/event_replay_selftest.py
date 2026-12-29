import json,pathlib,tempfile
import event_replay as e
A='00000000-0000-4000-8000-000000000101';S='00000000-0000-4000-8000-000000000102'
row=dict(owner_id=A,session_id=S,job_id=None,request_sha256=None,event_type='SESSION_STARTED',code='LOCAL_AUTHORIZED')
stop=dict(row,event_type='SESSION_STOPPED',code='USER_STOP')
class Api:
    def __init__(self):self.data={};self.fail=True
    def request(self,path,body=None,method='GET'):
        if method=='POST':
            self.data[body['event_type']]=dict(body)
            if self.fail:self.fail=False;raise RuntimeError('lost acknowledgment')
            return None
        kind=path.split('event_type=eq.')[1].split('&')[0]
        return [self.data[kind]] if kind in self.data else []
with tempfile.TemporaryDirectory() as td:
    path=pathlib.Path(td)/'events.jsonl'
    def write(rows):path.write_text(''.join(json.dumps(dict(x,local_utc_epoch=1))+'\n' for x in rows))
    write([row,stop]);rows=e.read_journal(path,A,S);api=Api()
    assert e.replay(api,rows)==2 and e.replay(api,rows)==0 and len(api.data)==2
    api.data['SESSION_STOPPED']['code']='TIME_LIMIT'
    try:e.replay(api,rows);raise AssertionError('conflict')
    except ValueError:pass
    for bad in [[row,row],[dict(row,owner_id=S)],[dict(row,code='UNKNOWN')],[dict(row,job_id='X')]]:
        write(bad)
        try:e.read_journal(path,A,S);raise AssertionError('invalid accepted')
        except ValueError:pass
    path.write_text('{}')
    try:e.read_journal(path,A,S);raise AssertionError('partial tail accepted')
    except ValueError:pass
print('PASS_SCOPED event replay: lost ACK, repeated replay, conflict and five invalid journals')
