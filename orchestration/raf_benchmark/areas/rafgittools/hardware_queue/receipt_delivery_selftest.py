"""Actual delivery helper, in-memory transport with independent failure modes."""
import receipt_delivery as d
import run
RAW=b'{"synthetic":true}'
class Api:
    def __init__(self,mode):self.mode=mode;self.rows=[];self.posts=0
    def request(self,path,body=None,method='GET'):
        if method=='POST':
            self.posts+=1
            if self.mode=='before':raise RuntimeError('lost before commit')
            if self.mode=='silent':return
            self.rows=[dict(body)]
            if self.mode=='conflict':self.rows[0]['receipt_text']='other'
            if self.mode in ('after','conflict'):raise RuntimeError('lost acknowledgment')
        else:return self.rows

def deliver(a):d.deliver(a,'JOB','owner','a'*64,RAW)
for mode in ('ok','after'):
    a=Api(mode);deliver(a);deliver(a);assert a.posts==1
for mode in ('before','silent','conflict'):
    a=Api(mode)
    try:deliver(a);raise AssertionError(mode)
    except (ValueError,RuntimeError):pass
    assert a.posts==1
print('PASS_SCOPED delivery: success, lost ACK, idempotence, precommit failure, missing readback, conflict')
