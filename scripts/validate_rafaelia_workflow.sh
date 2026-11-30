#!/usr/bin/env sh
# Canonical dependency-free gate for RAFAELIA longitudinal, content validity,
# toroidal research-cycle, GitHub Actions execution-evidence, platform assurance,
# evidence-backed compliance, uncertainty/urgency/ethics/license boundaries,
# executable gap-closure invariants, federated work-service entry, program-mission
# source cohesion, provider-enforcement policy scope, NOVOexport structural recount,
# and human-AI bivalent privacy contracts.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"

# Hosted POSIX reporting boundary. A pipeline ending in tee would return tee's
# status and could hide a failed validator even with set -e. Capture the command
# status explicitly, retain its stdout report (including failure diagnostics),
# then propagate that status. Stderr remains on the original CI channel.
run_report() (
  report=$1
  shift
  status=0
  "$@" > "$report" || status=$?
  cat "$report" || return $?
  return "$status"
)

python3 -m unittest discover -s tests -p 'test_canonical_gate_exit_status.py' -v

# Observation federation anti-regression: run on every quick/full START lane.
# Offline only. PASS is a source gate; merge authority remains with the provider.
python3 -m unittest discover -s tests -p 'test_observation_pr_receipt_v1.py' -v


# Drive custody strict negative fixture gate; provider readback remains separate.
python3 -m unittest discover -s tests -p 'test_drive_custody_rmr_pair_v1.py' -v

# Scoped Drive manifest and matrix parser guard. These are synthetic-only Python
# tests. Private provider SQL still requires an independently authorized, exact
# database session; a Python PASS must not promote a provider or B0160 claim.
python3 -m unittest discover -s tests -p 'test_drive_identity_partition_reconcile_v1.py' -v
python3 -m unittest discover -s tests -p 'test_drive_metadata_fingerprint_contracts_v1.py' -v
python3 -m unittest discover -s tests -p 'test_drive_capture_gate_matrix_v2.py' -v

# Android API minor-level consistency guard: fail closed before Gradle/CodeQL.
# This validates source+CI configuration only; AAR build and device E2E remain separate.
python3 -m unittest discover -s tests -p 'test_android_api_37_1_gradle_ci_contract_v1.py' -v

python3 -m unittest discover -s tests -p 'test_workflow_session_contract.py' -v
python3 scripts/workflow_session_contract.py validate-index workflow-master-index.json
python3 scripts/workflow_session_contract.py validate-session \
  workflow-master-index.json examples/workflow_session.example.json
python3 scripts/workflow_session_contract.py summarize \
  workflow-master-index.json examples/workflow_session.example.json

python3 -m unittest discover -s tests/federation \
  -p 'test_workflow_master_crosswalk.py' -v
python3 scripts/federation/validate_workflow_master_crosswalk.py \
  --semantic workflow-master-index.json \
  --control configs/workflow-master-index.json \
  --crosswalk configs/workflow-master-index.crosswalk.v1.json \
  --report artifacts/workflow-master-crosswalk-report.json

python3 -m unittest discover -s tests/federation \
  -p 'test_normative_reference_registry.py' -v
python3 scripts/federation/validate_normative_reference_registry.py \
  --registry configs/normative-reference-registry.v1.json \
  --report artifacts/normative-reference-registry-report.json

python3 -m unittest discover -s tests -p 'test_content_validity_contract.py' -v
python3 scripts/content_validity_contract.py validate-contract \
  configs/content_validity_contract.json
python3 scripts/content_validity_contract.py validate-manifest \
  configs/content_validity_contract.json examples/content_validity.example.json
python3 scripts/content_validity_contract.py summarize \
  configs/content_validity_contract.json examples/content_validity.example.json

python3 -m unittest discover -s tests -p 'test_toroidal_research_cycle.py' -v
python3 scripts/toroidal_research_cycle.py validate-contract \
  configs/toroidal_research_cycle_contract.json
python3 scripts/toroidal_research_cycle.py validate-manifest \
  configs/toroidal_research_cycle_contract.json \
  examples/toroidal_research_cycle.example.json
python3 scripts/toroidal_research_cycle.py summarize \
  configs/toroidal_research_cycle_contract.json \
  examples/toroidal_research_cycle.example.json

python3 -m unittest discover -s tests -p 'test_actions_execution_evidence.py' -v
python3 scripts/actions_execution_evidence.py validate-contract \
  configs/actions_execution_evidence_contract.json
python3 scripts/actions_execution_evidence.py validate-manifest \
  configs/actions_execution_evidence_contract.json \
  examples/actions_execution_evidence.example.json
python3 scripts/actions_execution_evidence.py summarize \
  configs/actions_execution_evidence_contract.json \
  examples/actions_execution_evidence.example.json

python3 -m unittest discover -s tests \
  -p 'test_platform_assurance_control_plane.py' -v
python3 scripts/platform_assurance_control_plane.py \
  configs/platform-assurance/index.json \
  --write-report artifacts/platform-assurance-report.json

python3 -m unittest discover -s tests \
  -p 'test_compliance_evidence_boundary.py' -v
python3 scripts/validate_compliance_evidence_boundary.py \
  --strict --write-report

# Uncertainty/urgency + ethics/license-by-design gate. This validates references
# and rights metadata only; it does not infer permissions, promote scientific
# claims, or mutate the source repositories named in the evidence snapshot.
python3 -m unittest discover -s tests \
  -p 'test_uncertainty_urgency_ethics_license.py' -v
python3 scripts/validate_uncertainty_urgency_ethics_license.py \
  --strict \
  --write-report artifacts/uncertainty-urgency-ethics-license-report.json

# Executable gap-closure gate: unresolved states remain explicit, READY_TO_TEST
# is not a resolution, and evidence cannot be inherited across commits/devices.
python3 -m unittest discover -s tests \
  -p 'test_gap_closure_execution.py' -v
run_report artifacts/gap-closure-execution-report.json \
  python3 scripts/check_gap_closure_ledger.py

# Federated entry/service gate. This proves the routing/work-envelope contract
# only. It does not prove Mapa merge state, producer runtime, device execution,
# dataset-wide privacy/security, or target claims.
python3 -m unittest discover -s tests \
  -p 'test_agent_entry_kernel.py' -v
run_report artifacts/agent-entry-kernel-report.json \
  python3 scripts/check_agent_entry_kernel.py

# Seven knowledge/work guards projection. This adapter is owned by RafGitTools
# and consumes the merged Mapa knowledge-work-house contract by reference.
# Structural readiness is not producer/runtime/scientific claim approval.
python3 -m unittest discover -s tests \
  -p 'test_knowledge_work_seven_guards.py' -v
run_report artifacts/knowledge-work-seven-guards-report.json \
  python3 scripts/validate_knowledge_work_seven_guards.py \
  examples/knowledge-work-seven-guards.example.json
python3 -m unittest discover -s tests \
  -p 'test_federated_work_item.py' -v
python3 scripts/validate_federated_work_item.py \
  examples/federated_work_item.fgap-fnext-20260819.json \
  --report artifacts/federated-work-item-report.json

# Program-mission source cohesion gate. Dataset is context, model output is a
# proposal, LEARN is append-only memory, and none of those planes can become
# mission or execution authority. Structural PASS does not authorize training,
# weight updates, runtime/device execution or claim promotion.
python3 -m unittest discover -s tests \
  -p 'test_program_mission_source_cohesion.py' -v
run_report artifacts/program-mission-source-cohesion-report.json \
  python3 scripts/check_program_mission_source_cohesion.py

# NOVOexport full-recount mechanics gate. This uses only synthetic fixtures in
# CI: the private 000..050 corpus remains external evidence. Tests require a
# contiguous shard set, fail closed on malformed/ambiguous identity, separate
# observations from unique/duplicated IDs, omit message bodies from receipts,
# and preserve DATASET_INFORMS != MISSION_AUTHORITY with no training or weights.
python3 -m unittest discover -s tests \
  -p 'test_novoexport_full_recount.py' -v

# Public official-data custody gate. This validates allowlisted source routing,
# privacy minimization, separation of provider API credentials from GitHub PATs,
# source/projection hashing, salary aggregation and PLECT claim boundaries.
# PASS here is structural only; it does not prove a live Portal API execution.
python3 -m unittest discover -s tests \
  -p 'test_public_data_custody_ingest.py' -v

# START single-root provider-enforcement policy gate. V1/V2 remain preserved as
# append-only historical snapshots; V3 is the live topology contract. PASS here
# proves only source/governance coherence of the prepared provider policy. It
# never proves GitHub administration application, ruleset enforcement, review
# enforcement, merge rejection, physical runtime, model training or claims.
python3 -m unittest discover -s tests \
  -p 'test_main_provider_enforcement_plan_v3.py' -v
run_report artifacts/main-provider-enforcement-plan-v3-report.json \
  python3 scripts/validate_main_provider_enforcement_plan_v3.py

# Human-AI bivalent privacy middleware: tests and semantic validation are part
# of the existing canonical gate, not a competing workflow. The generated
# report proves contract evaluation only; it never promotes target runtime.
python3 -m unittest discover -s tests \
  -p 'test_human_ai_middleware.py' -v
python3 scripts/validate_human_ai_middleware.py \
  examples/human-ai-middleware/request.safe.json \
  --adapters configs/human-ai-middleware/adapters.v1.json \
  --report artifacts/human-ai-middleware-checkout-validation.json


# ContextBundle V2 compatibility gate. This closes only the source-contract
# collision discovered across three historical V1 variants. It does not prove
# downstream consumer migration, model runtime, Android wiring, or Git writes.
python3 -m unittest discover -s tests \
  -p 'test_context_bundle_v2.py' -v
python3 scripts/context_bundle_v2.py validate \
  examples/context-bundle-v2/native.example.json

# Semantic Context Exam V1. This gate operates above tokenizer internals:
# type/unit/dimension, transform/invariant, provenance, execution state and
# claim authority. PASS means safe context-operation semantics only; it does
# not prove model runtime, physical interpretation or external validity.
python3 -m unittest discover -s tests \
  -p 'test_semantic_context_exam.py' -v
python3 scripts/semantic_context_exam.py validate-contract \
  configs/semantic_context_exam_contract.v1.json
python3 scripts/semantic_context_exam.py evaluate \
  configs/semantic_context_exam_contract.v1.json \
  examples/semantic-context-exam/bridge-that-refused-to-lie.example.json \
  --report artifacts/semantic-context-exam-report.json

make -C rafaelia/block1 clean check
make -C rafaelia/block1 clean

# Public signature page contract: validates JSON, text parity, unbound state and secret placeholders.
bash scripts/validate_rafaelia_signing_contract.sh


# Mapa session-agent resolver: exact source binding, read-only route and no execution claim.
python3 -m unittest discover -s tests -p 'test_resolve_session_ai_work_packet.py' -v
python3 scripts/validate_practice_router.py configs/practice-router.v1.json --route session-ai-dispatch


# Authorial Omega Hypervisor executor V1. This validates only the clean state/custody
# implementation, exact Mapa manifest pin and authorial-payload identity boundary.
# It does not promote Vectra/PCR inherited code, hardware virtualization, physical
# device runtime, provider state or legal authorship of newly generated glue.
python3 -m unittest discover -s tests \
  -p 'test_authorial_omega_hypervisor_executor.py' -v
python3 scripts/validate_authorial_omega_hypervisor_executor.py

# ToolRouter / GovernanceGate coherence. An allowlisted tool must have a concrete
# router handler, every concrete handler must be represented in the registry, and
# deferred Git writes must retain the durable queue boundary. PASS is structural
# source evidence only; it does not prove WorkManager execution or remote Git I/O.
python3 -m unittest discover -s tests -p 'test_tool_router_registry.py' -v
python3 scripts/validate_tool_router_registry.py \
  --report artifacts/tool-router-registry-report.json

# Runtime-lock successor gate. Rebuild the exact candidate from its predecessor
# plus the observed producer heads, require byte-identical receipt binding, and
# prove that unresolved artifact hashes still block promotion. Synthetic in-memory
# integration/authorization fixtures isolate the artifact-hash falsifier only;
# they are never persisted as evidence and execution remains NOT_RUN.
python3 -m unittest discover -s tests -p 'test_runtime_lock_successor_20261003.py' -v
python3 scripts/validate_runtime_lock_successor.py \
  data/runtime-lock-candidates/runtime-lock-candidate-20261001T193906Z.json \
  data/runtime-lock-candidates/runtime-lock-observation-20261003T214824Z.json \
  data/runtime-lock-candidates/runtime-lock-candidate-20261003T214824Z.json \
  data/runtime-lock-candidates/runtime-lock-refresh-receipt-20261003T214824Z.json \
  --report artifacts/runtime-lock-successor-validation-report.json

# Specialized freestanding L0 kernel via existing START coherence shell.
# PASS means detector caught the incompatible legacy baseline, NOT Gradle readiness.
python3 -m unittest discover -s tests -p 'test_l0_toolchain_matrix_v1.py' -v
python3 scripts/verify_l0_toolchain_shell_v1.py \
  --report artifacts/toolchain-l0-v1.json

# RafGitFS cache admission/commit serialization contract and negative controls.
python3 -m unittest discover -s tests \
  -p 'test_validate_rafgitfs_cache_offline.py' -v
python3 scripts/validate_rafgitfs_cache_offline.py
