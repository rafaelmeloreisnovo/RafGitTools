import pathlib,tempfile
import drive_outbox as d
class Mock:
    def __init__(self):self.files={};self.n=0;self.lost=True;self.shared=False
    def metadata(self,id):
        if id=='root':return dict(id=id,shared=self.shared,trashed=False,mimeType='application/vnd.google-apps.folder',capabilities={'canAddChildren':True})
        return self.files[id][0] if id in self.files else None
    def new_id(self):self.n+=1;return 'file'+str(self.n)
    def create(self,id,folder,name,raw):
        assert id not in self.files;self.files[id]=(dict(id=id,name=name,parents=[folder],shared=False,trashed=False,mimeType='application/json'),raw)
        if self.lost:self.lost=False;raise RuntimeError('lost ACK')
    def read(self,id):return self.files[id][1]
with tempfile.TemporaryDirectory() as td:
    p=pathlib.Path(td)/'receipt.json';p.write_bytes(b'{"synthetic":true}\n');p.chmod(0o600);m=Mock()
    a=d.send(m,'root',p);assert d.send(m,'root',p)==a and m.n==1 and len(m.files)==1
    m.shared=True
    try:d.send(m,'root',p);raise AssertionError('shared root')
    except ValueError:pass
    m.shared=False;m.files[a['id']]=(m.files[a['id']][0],b'wrong')
    try:d.send(m,'root',p);raise AssertionError('wrong bytes')
    except ValueError:pass
    p.write_bytes(b'changed')
    try:d.send(m,'root',p);raise AssertionError('changed source')
    except ValueError:pass
print('PASS_SCOPED Drive outbox mock: lost ACK, replay, shared root, byte mismatch, changed source')
