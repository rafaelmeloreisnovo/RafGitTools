"""Reconcile ambiguous receipt POST outcomes by exact readback, never overwrite."""
import run

RECEIPTS='/rest/v1/raf_bench_receipts_v1'

def deliver(api, job, owner, digest, raw):
    payload=dict(job_id=job,owner_id=owner,request_sha256=digest,
                 receipt_text=raw.decode('utf-8'),receipt_sha256=run.sha(raw))
    path=RECEIPTS+'?select=receipt_text,receipt_sha256&job_id=eq.'+job
    def confirmed():
        rows=api.request(path)
        run.require(type(rows)==list and len(rows)<=1,'receipt lookup')
        if not rows:return False
        row=rows[0]
        run.require(row['receipt_text'].encode('utf-8')==raw and
                    row['receipt_sha256']==payload['receipt_sha256'],'server receipt conflict')
        return True
    if confirmed():return
    try:
        api.request(RECEIPTS,payload,'POST')
    except Exception:
        # A POST may have committed even if its response was lost.
        # Accept only a byte-identical readback; absent/unknown is failure.
        if not confirmed():raise
        return
    run.require(confirmed(),'server receipt readback missing')
