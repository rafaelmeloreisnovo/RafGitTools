"""Real child timeout, failure, lock recovery, and native receipt validation."""
import json, os, pathlib, subprocess, sys, tempfile, time
import run, evidence
with tempfile.TemporaryDirectory() as td:
    os.environ['HOME']=td
    state=pathlib.Path(td)/'.local/state/rafbenchmark'
    d=dict(schema='raf.hardware-bench.v1',job_id='WATCHDOG',workload='relmat256',rounds=1,samples=2,seed=42,input='SYNTHETIC_ONLY',claim_allowed=False)
    raw=json.dumps(d).encode();orig=run.watchdog_call
    def forced(args,raw,timeout):
        return orig([sys.executable,'-c','import time;time.sleep(60)'],raw,0.2)
    run.watchdog_call=forced
    t=time.monotonic()
    try:run.execute(raw,'TEST',run.sha(raw));raise AssertionError('timeout not raised')
    except subprocess.TimeoutExpired:pass
    assert time.monotonic()-t<10 and not (state/'run.lock').exists() and not list(state.glob('*.json'))
    run.watchdog_call=lambda a,b,c: orig([sys.executable,'-c','raise SystemExit(9)'],b,c)
    try:run.execute(raw,'TEST',run.sha(raw));raise AssertionError('child failure not raised')
    except subprocess.CalledProcessError:pass
    assert not (state/'run.lock').exists() and not list(state.glob('*.json'))
    run.watchdog_call=orig
    path=run.execute(raw,'TEST',run.sha(raw));r=evidence.validate(path.read_bytes(),d,run.sha(raw))
    assert r['payload']['watchdog_seconds']==30 and len(r['payload']['native_worker_sha256'])==64
    assert not (state/'run.lock').exists()
print('PASS_SCOPED watchdog: actual child timeout, nonzero exit, no false receipt, lock recovery, native success')
