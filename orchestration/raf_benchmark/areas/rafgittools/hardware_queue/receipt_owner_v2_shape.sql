-- Reference for applied Supabase migration raf_bench_receipt_owner_v2_shape_gate.
-- Additive constraint; inspect current data before applying elsewhere.
alter table public.raf_bench_receipts_v1 add constraint raf_bench_receipt_v2_owner_shape check ((
(receipt_text::jsonb #>> '{payload,request_ref}') = 'SUPABASE_OWNER_MAILBOX_V2:' || owner_id::text
and receipt_text::jsonb #>> '{payload,schema}' = 'raf.hardware-receipt.v1'
and receipt_text::jsonb #>> '{payload,state}' = 'PASS_SCOPED_SYNTHETIC'
and receipt_text::jsonb #>> '{payload,measurement_protocol}' = 'RAF_ALTERNATING_ORACLE_V2'
and receipt_text::jsonb ->> 'payload_sha256' ~ '^[0-9a-f]{64}$'
and receipt_text::jsonb #>> '{payload,kernel_sha256}' ~ '^[0-9a-f]{64}$'
and receipt_text::jsonb #>> '{payload,binary_sha256}' ~ '^[0-9a-f]{64}$'
and receipt_text::jsonb #>> '{payload,controller_sha256}' ~ '^[0-9a-f]{64}$'
and jsonb_typeof(receipt_text::jsonb #> '{payload,samples}') = 'array'
and jsonb_typeof(receipt_text::jsonb #> '{payload,work_counts}') = 'object'
and jsonb_typeof(receipt_text::jsonb #> '{payload,output_checksum_u64}') = 'number'
and jsonb_typeof(receipt_text::jsonb #> '{payload,dense_median_ns}') = 'number'
and jsonb_typeof(receipt_text::jsonb #> '{payload,sparse_median_ns}') = 'number'
) is true);
