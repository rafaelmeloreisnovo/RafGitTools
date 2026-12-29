-- Applied migration reference, not an automatic startup action.
alter table public.raf_bench_events_v1 add constraint raf_bench_event_logical_identity_v1 unique nulls not distinct (owner_id,session_id,event_type,job_id);
