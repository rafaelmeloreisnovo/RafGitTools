import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,rmSync,writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';
import {reconcile,runState,proposal,category,priority,readTree,digest,bindRunObservation,build} from '../branch_quality_feedback_v1.mjs';
const a={mode:'100644',type:'blob',oid:'a'.repeat(40)},b={...a,oid:'b'.repeat(40)};
const rc=(x,y)=>reconcile(x,y,['lab','integration']);
test('identical path, mode and oid excluded from work',()=>assert.deepEqual(rc({a},{a}).counts,{IDENTICAL:1,SOURCE_ONLY:0,TARGET_ONLY:0,DIVERGENT:0}));
test('mode change cannot be same',()=>assert.equal(rc({a},{a:{...a,mode:'100755'}}).rows[0].state,'DIVERGENT'));
test('different bytes remain uncertain',()=>assert.equal(rc({a},{a:b}).rows[0].uncertainty,'TOKEN_VAZIO_SEMANTIC_EQUIVALENCE'));
test('source-only not deletion verdict',()=>assert.equal(rc({a},{}).rows[0].action,'REVIEW_ONLY'));
test('target-only not import verdict',()=>assert.equal(rc({},{a}).rows[0].state,'TARGET_ONLY'));
test('same parent path never inferred equivalent',()=>assert.equal(rc({'x/a':a},{'x/b':a}).rows.length,2));
test('reject direct lab-main',()=>assert.throws(()=>reconcile({}, {},['lab','main'])));
test('workflow P0',()=>assert.equal(rc({'.github/workflows/q.yml':a},{}).rows[0].urgency,'P0'));
test('legacy workflow not active',()=>assert.notEqual(category('.github/workflows-legacy/q.yml'),'ACTIVE_WORKFLOW'));
test('zero jobs != test fail',()=>assert.equal(runState({status:'completed',conclusion:'failure'},[]),'TOKEN_VAZIO_PROVIDER_NO_VISIBLE_STEPS'));
test('not scoped observed job != pass',()=>assert.equal(runState({status:'completed',conclusion:'success'},undefined),'TOKEN_VAZIO_JOB_EXECUTION'));
test('unauthorized job access typed',()=>assert.equal(runState({status:'completed',conclusion:'success'},{error:true}),'TOKEN_VAZIO_JOB_ACCESS'));
test('queue not test',()=>assert.equal(runState({status:'queued'},[]),'QUEUED_OR_IN_PROGRESS'));
test('step success no claim',()=>assert.equal(runState({status:'completed',conclusion:'success'},[{steps:[{name:'Checkout'}]}]),'RUN_SUCCESS_STEPS_OBSERVED'));
test('approval cannot itself enable execution',()=>assert.equal(proposal({base:a.oid,head:b.oid,patch_sha256:'c'.repeat(64),blockers:[],approval:{valid:true}}).execution_allowed,false));
test('blockers preserved irrespective of approval',()=>assert.deepEqual(proposal({base:a.oid,head:b.oid,patch_sha256:'c'.repeat(64),blockers:['PRIVACY'],approval:true}).blockers,['PRIVACY']));
test('wrong ref syntax denied',()=>assert.throws(()=>readTree('.', 'HEAD')));
test('hash binds exact refs',()=>assert.notEqual(proposal({base:a.oid,head:b.oid,patch_sha256:'c'.repeat(64),blockers:[]}).proposal_sha256,proposal({base:b.oid,head:a.oid,patch_sha256:'c'.repeat(64),blockers:[]}).proposal_sha256));
test('deterministic priority',()=>assert.ok(priority({urgency:'P0',domain:'GOVERNANCE',path:'z'},{urgency:'P1',domain:'TEST',path:'a'})<0));
test('null prototype key safe',()=>assert.equal(rc({},JSON.parse('{"__proto__":{"oid":"x","mode":"m","type":"blob"}}')).rows.length,1));

const run={id:42,name:'fixture',status:'completed',conclusion:'success',head_sha:a.oid,event:'push'};
const job={run_id:42,head_sha:a.oid,steps:[{name:'test'}]};
const bind=(r=run,j=[job])=>bindRunObservation('lab',a.oid,r,j);
test('stale green cannot inherit target evidence',()=>{
  const o=bind({...run,head_sha:b.oid,event:'pull_request'});
  assert.equal(o.observed_state,'STALE_OR_FOREIGN_HEAD');
  assert.equal(o.observed_head_sha,b.oid);assert.equal(o.event,'pull_request');
  assert.equal(o.claim_allowed,false);
});
test('missing run head cannot be labeled exact',()=>assert.equal(bind({...run,head_sha:undefined}).observed_state,'TOKEN_VAZIO_RUN_IDENTITY'));
test('foreign event does not become push',()=>assert.equal(bind({...run,event:'pull_request'}).observed_state,'NON_PUSH_OR_UNKNOWN_EVENT'));
test('missing job SHA fails closed',()=>assert.equal(bind(run,[{...job,head_sha:undefined}]).observed_state,'TOKEN_VAZIO_JOB_IDENTITY'));
test('different job run fails closed',()=>assert.equal(bind(run,[{...job,run_id:43}]).observed_state,'TOKEN_VAZIO_JOB_IDENTITY'));
test('exact push and exact job retain bounded observation',()=>assert.equal(bind().observed_state,'RUN_SUCCESS_STEPS_OBSERVED'));
test('exact run with skipped/no steps does not imply test pass',()=>assert.equal(bind(run,[]).observed_state,'TOKEN_VAZIO_PROVIDER_NO_VISIBLE_STEPS'));

test('build integrates binding, preserves actual foreign head and event',()=>{
  const dir=mkdtempSync(join(tmpdir(),'rfgt-branch-quality-'));
  try {
    const git=(...args)=>execFileSync('git',['-C',dir,...args],{encoding:'utf8'}).trim();
    git('init','-q');git('config','user.name','fixture');git('config','user.email','fixture@example.invalid');
    writeFileSync(join(dir,'a'),'fixture');git('add','a');git('-c','commit.gpgsign=false','commit','-qm','fixture');
    const ref=git('rev-parse','HEAD');
    const refs=Object.fromEntries(['lab','integration','release','main'].map(k=>[k,ref]));
    const stale={...run,head_sha:ref==='f'.repeat(40)?'e'.repeat(40):'f'.repeat(40),event:'pull_request'};
    const output=build(dir,refs,{runs:{lab:[stale]},jobs:{42:[job]}});
    assert.equal(output.ci[0].observed_state,'STALE_OR_FOREIGN_HEAD');
    assert.equal(output.ci[0].observed_head_sha,stale.head_sha);
    assert.equal(output.ci[0].event,'pull_request');
    assert.equal(output.ci[0].claim_allowed,false);
  }finally{rmSync(dir,{recursive:true,force:true});}
});
