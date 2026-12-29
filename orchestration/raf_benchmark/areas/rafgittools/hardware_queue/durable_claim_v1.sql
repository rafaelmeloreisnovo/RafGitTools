-- Reference of the applied migration raf_bench_durable_claim_v1.
-- Preflight: no legacy receipts; old clients cannot submit after this migration.
create table public.raf_bench_claims_v1(
 job_id text primary key,
 owner_id uuid not null,
 request_sha256 text not null,
 claim_id uuid not null,
 created_at timestamptz not null default now(),
 unique(job_id,owner_id,request_sha256,claim_id),
 foreign key(job_id,owner_id,request_sha256) references public.raf_bench_jobs_v1(job_id,owner_id,request_sha256)
);
alter table public.raf_bench_claims_v1 enable row level security;
revoke all on public.raf_bench_claims_v1 from public,anon,authenticated;
grant select on public.raf_bench_claims_v1 to authenticated;
grant insert(job_id,owner_id,request_sha256,claim_id) on public.raf_bench_claims_v1 to authenticated;
create policy raf_bench_claim_owner_read on public.raf_bench_claims_v1 for select to authenticated using ((select auth.uid())=owner_id);
create policy raf_bench_claim_owner_insert on public.raf_bench_claims_v1 for insert to authenticated with check (
 (select auth.uid())=owner_id and exists(select 1 from public.raf_bench_pending_v1 j where j.job_id=raf_bench_claims_v1.job_id and j.owner_id=raf_bench_claims_v1.owner_id and j.request_sha256=raf_bench_claims_v1.request_sha256)
);
alter table public.raf_bench_receipts_v1 add column claim_id uuid generated always as ((receipt_text::jsonb #>> '{payload,claim_id}')::uuid) stored not null;
alter table public.raf_bench_receipts_v1 add constraint raf_bench_receipt_claim_fk_v1 foreign key(job_id,owner_id,request_sha256,claim_id) references public.raf_bench_claims_v1(job_id,owner_id,request_sha256,claim_id);
