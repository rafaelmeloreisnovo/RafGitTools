import contextlib,io,os,tempfile,urllib.request,urllib.error
import lab_session as s
OWNER='00000000-0000-4000-8000-000000000101'
with tempfile.TemporaryDirectory() as td:
    os.environ['HOME']=td
    output=io.StringIO();urls=[]
    def watch(api,owner,state,minutes,interval):
        assert owner==OWNER and state.name==OWNER
        url=output.getvalue().split('CONSOLE ')[-1].strip();base,token=url.split('#');urls.append(base)
        req=urllib.request.Request(base+'receipts',headers={'Authorization':'Bearer '+token})
        with urllib.request.urlopen(req,timeout=2) as r:assert r.status==200 and b'"receipts":[]' in r.read()
        raise RuntimeError('synthetic dispatch failure')
    s.middleware.watch=watch
    try:
        with contextlib.redirect_stdout(output):s.serve(object(),OWNER,1,10,0)
        raise AssertionError('failure hidden')
    except RuntimeError as e:assert str(e)=='synthetic dispatch failure'
    try:urllib.request.urlopen(urls[0],timeout=1);raise AssertionError('console not closed')
    except (urllib.error.URLError,ConnectionError):pass
print('PASS_SCOPED single session: live console HTTP, owner scope, dispatch failure propagated, console closed')
