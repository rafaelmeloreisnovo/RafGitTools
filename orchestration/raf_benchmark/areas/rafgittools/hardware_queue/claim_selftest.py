import pathlib,tempfile
import claim
OWNER='00000000-0000-4000-8000-000000000101'
H='a'*64
class Api:
    def __init__(self):self.rows={};self.lost=True
    def request(self,path,body=None,method='GET'):
        if method=='POST':
            assert body['job_id'] not in self.rows
            self.rows[body['job_id']]=body
            if self.lost:self.lost=False;raise RuntimeError('lost ACK')
        else:
            job=path.rsplit('=eq.',1)[-1];return [self.rows[job]] if job in self.rows else []
with tempfile.TemporaryDirectory() as td:
    a=pathlib.Path(td)/'a';b=pathlib.Path(td)/'b';a.mkdir(mode=0o700);b.mkdir(mode=0o700);api=Api()
    cid=claim.reserve(api,a,OWNER,'A',H)
    assert claim.reserve(api,a,OWNER,'A',H)==cid and len(api.rows)==1
    try:claim.reserve(api,b,OWNER,'A',H);raise AssertionError('second device accepted')
    except ValueError as e:assert 'BLOCKED_CLAIM' in str(e)
    assert claim.reserve(api,b,OWNER,'B',H)!=cid
    for bad in ('../escape','A/B'):
        try:claim.reserve(api,a,OWNER,bad,H);raise AssertionError('unsafe path')
        except ValueError:pass
    (a/('claim-A-'+H+'.lock')).write_text('bad')
    try:claim.reserve(api,a,OWNER,'A',H);raise AssertionError('corrupt claim')
    except ValueError:pass
print('PASS_SCOPED claim: lost ACK, same-device recovery, second device rejected, new job, path and corruption')
