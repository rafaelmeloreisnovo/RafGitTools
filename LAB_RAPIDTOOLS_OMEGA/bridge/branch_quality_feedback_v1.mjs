// Read-only adapter for RafGitTools bridge; no provider mutations, secrets or auto-promotions.
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
export const edges=[['lab','integration'],['integration','release'],['release','main']];
const validSha=s=>typeof s==='string'&&/^[a-f0-9]{40}$/.test(s);
export const digest=x=>createHash('sha256').update(typeof x==='string'||Buffer.isBuffer(x)?x:JSON.stringify(x)).digest('hex');
export function readTree(repo,sha) {
  if(!validSha(sha)) throw Error('EXACT_REF_REQUIRED');
  const git=(...a)=>execFileSync('git',['-C',repo,...a],{maxBuffer:64*1024*1024});
  if(git('rev-parse',sha+'^{commit}').toString().trim()!==sha) throw Error('REF_MISMATCH');
  const data=git('ls-tree','-rz','--full-tree',sha);
  const result={};
  const decoded=new TextDecoder('utf-8',{fatal:true}).decode(data);
  for(const record of decoded.split('\0').filter(Boolean)){
    const pos=record.indexOf('\t'), [mode,type,oid]=record.slice(0,pos).split(' '), p=record.slice(pos+1);
    if(!p||!validSha(oid)||!['100644','100755','120000','160000'].includes(mode)||!['blob','commit'].includes(type)||Object.hasOwn(result,p)) throw Error('TREE_RECORD_INVALID');
    Object.defineProperty(result,p,{value:{mode,type,oid},enumerable:true});
  }
  return {tree:git('rev-parse',sha+'^{tree}').toString().trim(),files:result,listing_sha256:digest(data)};
}
export function category(p) {
  if(p.startsWith('.github/workflows/')) return 'ACTIVE_WORKFLOW';
  if(p.startsWith('.github/')||/credential|license|provenance|authority|^AGENTS\.md$/i.test(p))return 'GOVERNANCE';
  if(/^tests?\//i.test(p)||/(^|\/)test_[^/]+/.test(p))return 'TEST';
  if(/^data\//.test(p)||/^results\//.test(p))return 'DATA_RESULT';
  if(/\.(py|js|mjs|ts|c|h|cpp|java|kt|rs|sh|sql|ya?ml)$/i.test(p))return 'IMPLEMENTATION_CONFIG';
  if(/\.(md|txt|rst)$/i.test(p))return 'DOCUMENTATION';
  return 'OTHER';
}
export function reconcile(a,b,edge) {
  if(!edges.some(x=>x.join('>')===edge.join('>')))throw Error('TRANSITION_NOT_AUTHORIZED');
  const counts={IDENTICAL:0,SOURCE_ONLY:0,TARGET_ONLY:0,DIVERGENT:0}, rows=[];
  const paths=[...new Set([...Object.keys(a),...Object.keys(b)])].sort();
  for(const p of paths){
    const x=Object.hasOwn(a,p)?a[p]:null,y=Object.hasOwn(b,p)?b[p]:null;
    const state=!x?'TARGET_ONLY':!y?'SOURCE_ONLY':x.oid===y.oid&&x.mode===y.mode&&x.type===y.type?'IDENTICAL':'DIVERGENT';
    counts[state]++;
    if(state==='IDENTICAL')continue;
    const domain=category(p);
    const urgency=['ACTIVE_WORKFLOW','GOVERNANCE'].includes(domain)?'P0':domain==='TEST'||domain==='DATA_RESULT'||domain==='IMPLEMENTATION_CONFIG'?'P1':'P2';
    const uncertainty=state==='DIVERGENT'?'TOKEN_VAZIO_SEMANTIC_EQUIVALENCE':'TOKEN_VAZIO_PATH_HISTORY_AUTHORITY';
    rows.push({path:p,directory:path.posix.dirname(p),domain,urgency,state,source:x,target:y,uncertainty,
      action:'REVIEW_ONLY',reason:'Tree comparison does not establish deletion, addition history, correctness or authorization.',
      next_gate:state==='DIVERGENT'?'Compare exact blobs, ancestry, tests, license and approved minimal forward-port.':'Recover ancestry/path history and confirm destination ownership before candidate.',
      claim_allowed:false});
  }
  return {edge,counts,rows,claim_allowed:false};
}
export function runState(run,jobs) {
  if(run.status!=='completed')return 'QUEUED_OR_IN_PROGRESS';
  if(jobs===undefined)return 'TOKEN_VAZIO_JOB_EXECUTION';
  if(!Array.isArray(jobs))return 'TOKEN_VAZIO_JOB_ACCESS';
  const steps=jobs.flatMap(j=>j.steps||[]);
  if(steps.length===0)return 'TOKEN_VAZIO_PROVIDER_NO_VISIBLE_STEPS';
  // Generic steps are not sufficient to attribute a test or scientific result.
  return run.conclusion==='success'?'RUN_SUCCESS_STEPS_OBSERVED':run.conclusion==='failure'?'RUN_FAILURE_STEPS_OBSERVED_REVIEW_CAUSE':'RUN_OTHER_STEPS_OBSERVED';
}
// A provider observation can be associated with a target only after its actual
// event and immutable head are checked. Retain stale/foreign observations as
// diagnostic evidence rather than manufacturing an exact-head green result.
export function bindRunObservation(branch,ref,run,jobs) {
  const observation={branch,ref,observed_head_sha:run.head_sha??null,
    event:run.event??null,run_id:run.id,name:run.name,conclusion:run.conclusion,
    observed_state:'TOKEN_VAZIO_RUN_IDENTITY',claim_allowed:false};
  if(!validSha(run.head_sha)||!Number.isSafeInteger(run.id)||run.id<=0)return observation;
  if(run.head_sha!==ref)return {...observation,observed_state:'STALE_OR_FOREIGN_HEAD'};
  if(run.event!=='push')return {...observation,observed_state:'NON_PUSH_OR_UNKNOWN_EVENT'};
  if(Array.isArray(jobs)&&jobs.some(j=>j?.head_sha!==ref||j?.run_id!==run.id))
    return {...observation,observed_state:'TOKEN_VAZIO_JOB_IDENTITY'};
  return {...observation,observed_state:runState(run,jobs)};
}
export function priority(a,b){
  // Reuse Mapa lexicographic urgency; weights not calibrated across evidence cohorts.
  const cmp=(x,y)=>x===y?0:x<y?-1:1;
  return cmp(a.urgency,b.urgency)||cmp(a.domain,b.domain)||cmp(a.path,b.path);
}
export function proposal({base,head,patch_sha256,blockers,approval}){
  if(!validSha(base)||!validSha(head)||!/^[a-f0-9]{64}$/.test(patch_sha256||'')||!Array.isArray(blockers))throw Error('PROPOSAL_IDENTITY_REQUIRED');
  const proposal_sha256=digest({base,head,patch_sha256,blockers});
  return {base,head,patch_sha256,proposal_sha256,blockers,decision:approval===undefined?'AWAIT_HUMAN_DECISION':'EXTERNAL_APPROVAL_MUST_BE_VERIFIED',execution_allowed:false,automatic_merge:false,claim_allowed:false};
}
export function build(repo,refs,evidence){
  const trees={};for(const k of ['lab','integration','release','main'])trees[k]=readTree(repo,refs[k]);
  const matrix=edges.map(e=>reconcile(trees[e[0]].files,trees[e[1]].files,e));
  if(Object.keys(evidence.runs).some(b=>!Object.hasOwn(refs,b)))throw Error('RUN_BRANCH_NOT_BOUND');
  const ci=Object.entries(evidence.runs).flatMap(([branch,runs])=>runs.map(run=>bindRunObservation(branch,refs[branch],run,evidence.jobs[run.id])));
  return {schema:'rafaelia.branch-quality-feedback.adapter-candidate.v1',source_refs:refs,
    trees:Object.fromEntries(Object.entries(trees).map(([k,v])=>[k,{tree:v.tree,paths:Object.keys(v.files).length,listing_sha256:v.listing_sha256}])),
    matrix:matrix.map(m=>({...m,rows:m.rows.sort(priority)})),ci,
    decisions:{promotion:'HOLD',automatic_merge:false,credential_values_read:false,claim_allowed:false},
    gaps:['TOKEN_VAZIO_ANCESTRY_AND_PATCH_EQUIVALENCE_FOR_ALL_EDGES','TOKEN_VAZIO_EXACT_JOB_AND_TEST_SCOPE','TOKEN_VAZIO_PROVIDER_BRANCH_PROTECTION','TOKEN_VAZIO_INDEPENDENT_REVIEW','TOKEN_VAZIO_APPROVAL_OF_EACH_PROMOTION'],
    claim_allowed:false};
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  const [repo,refsFile,obsFile,outDir]=process.argv.slice(2);
  if(!outDir)throw Error('USAGE: repo refs.json provider-observations.json NEW_OUTPUT_DIR');
  const result=build(repo,JSON.parse(fs.readFileSync(refsFile)),JSON.parse(fs.readFileSync(obsFile)));
  fs.mkdirSync(outDir,{recursive:false}); // fail if exists; never overwrite history
  const write=(p,x)=>fs.writeFileSync(path.join(outDir,p),JSON.stringify(x,null,2)+'\n',{flag:'wx'});
  // Preserve source and target per row; directories are bounded categories, not verdicts.
  write('index.json',{...result,matrix:result.matrix.map(({rows,...m})=>({...m,row_count:rows.length}))});
  const by={}; for(const m of result.matrix)for(const row of m.rows){const k=row.urgency+'_'+row.domain;(by[k]??=[]).push({edge:m.edge,...row});}
  for(const [k,v] of Object.entries(by)){fs.mkdirSync(path.join(outDir,k));write(k+'/review.json',v);}
}
