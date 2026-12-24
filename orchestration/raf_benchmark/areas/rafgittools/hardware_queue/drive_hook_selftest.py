import contextlib,io,os,tempfile
import lab_session as s
OWNER='00000000-0000-4000-8000-000000000101'
with tempfile.TemporaryDirectory() as td:
    os.environ['HOME']=td;calls=[];drive=object();api=object()
    s.drive_outbox.private_folder=lambda d,f:calls.append(('folder',d,f))
    s.drive_outbox.sync_job=lambda a,d,f,o,state,j:calls.append(('sync',a,d,f,o,state.name,j))
    def watch(a,o,state,minutes,interval,on_return):
        on_return('JOB-A');on_return('JOB-B')
    s.middleware.watch=watch
    with contextlib.redirect_stdout(io.StringIO()):s.serve(api,OWNER,1,10,0,drive=drive,folder='private')
    assert calls==[('folder',drive,'private'),('sync',api,drive,'private',OWNER,OWNER,'JOB-A'),('sync',api,drive,'private',OWNER,OWNER,'JOB-B')]
print('PASS_SCOPED authorized Drive callback: folder preflight and two dispatch returns (mock provider)')
