> **S4 — 2027-01-02 | exact-head reconciliation candidate / HOLD:** [Roadmap, code, interoperabilidade e gates](audit/RAFGITTOOLS_ROADMAP_CODE_GATE_20270102.md) · observed main 1328f6edf86f59699251a412c40dbc5e567ebb77 · [START 53230668354](https://github.com/rafaelmeloreisnovo/RafGitTools/actions/runs/53230668354) (10 success / 13 skipped; separate Dependabot failure 53230852400). Latest bounded review/HOLD route, before older snapshots; not release or replacement for Mapa federated state. claim_allowed=false; release_allowed=false. All content below is the preserved predecessor snapshot.

> **Current navigation successor — 2026-10-31 · DRAFT/HOLD:** [HEAD-bound code/documentation reconciliation](HEAD_TRUTH_ROUTER_20261031.md) → [build guide](BUILD.md) → [dated current-state history](RAFGITTOOLS_CURRENT_STATE.md). This is a scoped code/config correction; the index below is a historical route until each target is individually verified.

> **Sucessor de navegação — 2026-10-25 · DRAFT/HOLD:** [censo integral da raiz e lacunas por Git HEAD](RAFAELIA_DOCS_RECONCILIATION_20261025.md). Este índice segue preservado como fotografia histórica até verificação individual dos alvos e status.

# Documentação RafGitTools

## Reconstrução rápida de contexto — humano / IA

Para reentrar no projeto sem varrer o corpus, comece por [`navigation/CONTEXT_RECONSTRUCTION_START_V1.md`](navigation/CONTEXT_RECONSTRUCTION_START_V1.md).

Para o corpus do Google Drive e a fronteira público/privado/compartilhado, use [`architecture/RAFGITTOOLS_DRIVE_CORPUS_START_HERE_V1.md`](architecture/RAFGITTOOLS_DRIVE_CORPUS_START_HERE_V1.md). Essa rota fixa o namespace canônico `conversations-000.json`…`conversations-050.json` (51 arquivos), mantém IDs/ACLs físicos no índice privado do Drive e deixa o repositório público apenas com a rota lógica, código, testes e documentação public-safe.

Camada machine-readable:

- [`../configs/context-reconstruction-routes.v1.json`](../configs/context-reconstruction-routes.v1.json) — intenção → fonte mínima → autoridade → serviço → evidência;
- [`../contracts/context-reconstruction-seed-v1.schema.json`](../contracts/context-reconstruction-seed-v1.schema.json) — semente reference-first de reconstrução;
- [`../examples/context-reconstruction-seed/minimal.example.json`](../examples/context-reconstruction-seed/minimal.example.json) — exemplo mínimo, sem corpus bruto.

Regra: esta camada **roteia** as autoridades abaixo; não as substitui e não promove claim.

### Próximo passo sem fricção — quando há várias lacunas

Depois de reconstruir o estado mínimo, não percorra backlog, corpus ou permutações até achar algo “interessante”. Use a rota machine-readable `NEXT_BEST_GATE` em [`../configs/context-reconstruction-routes.v1.json`](../configs/context-reconstruction-routes.v1.json).

Ela reutiliza, sem copiar sua lógica:

1. [`../configs/agent-entry-kernel.v1.json`](../configs/agent-entry-kernel.v1.json) — prioridade, autoridade, stop conditions, rollback e eixos não-compensatórios;
2. [`UNCERTAINTY_URGENCY_FRICTION_ETHICS_LICENSE_BY_DESIGN_V3.md`](UNCERTAINTY_URGENCY_FRICTION_ETHICS_LICENSE_BY_DESIGN_V3.md) — `TOKEN_VAZIO`, classes de fricção, providência, falsificador e receipt.

Ordem operacional resumida:

```text
P0 não-compensatório
→ dependência upstream
→ READY_TO_TEST + exit criterion
→ menor delta reversível/falsificável
→ blocker cross-repo de maior fan-out
→ observação não resolvida mais antiga
→ STOP no exit/authority/dependency/no-marginal-gain
```

`priority-selection != gap-closure != claim-promotion`. Um `TOKEN_VAZIO` bem tipado é saída válida quando identifica exatamente a fonte, autoridade, execução ou evidência ausente.


## Federação autoral — rota P0

Para conteúdo importado por autoria/proveniência, use esta rota antes de procurar no restante do corpus:

- [`federation/AUTHORIAL_FEDERATION_V1.md`](federation/AUTHORIAL_FEDERATION_V1.md) — entrada humano/IA;
- [`../configs/authorial-federation.v1.json`](../configs/authorial-federation.v1.json) — autoridade machine-readable de repo/ref/path/licença/estado;
- [`../federation/authorial/AGENTS.md`](../federation/authorial/AGENTS.md) — contrato escopado para agentes;
- [`../federation/authorial/README.md`](../federation/authorial/README.md) — regra de archive e promoção.

Invariantes: `REPO_OWNER != AUTHOR`, `HEADER_ADDED != SOLE_AUTHORSHIP` e `IMPORTED != INTEGRATED != TESTED != PASS`. Direitos/licença são resolvidos por caminho antes de qualquer adaptação.

## Rota gradual ética / exegese

Quando a intenção cruzar ética, Novo Testamento, linguagem, história e interpretação, use [`navigation/LOVE_NEIGHBOR_EXEGESIS_ROUTE_V1.md`](navigation/LOVE_NEIGHBOR_EXEGESIS_ROUTE_V1.md).

A rota começa em **amar o próximo como a si mesmo** e preserva a separação `TEXT != VARIANT != HISTORY != THEOLOGY != ETHICAL_APPLICATION`. Ela permite leitura espiritual/metafórica sem promover hipótese como fato, e usa `TOKEN_VAZIO` quando a fonte não sustenta a próxima passagem.

### Portfolio PRs — DMAIC one-pass ★ † ‡ (snapshot scoped)

- [Auditoria de 23 PRs abertas](audit/RAFGITTOOLS_PR_DMAIC_ONEPASS_20261023.md) — sobreposições, bifurcações, gates e R3 em leitura única.
- [Snapshot JSON](../configs/rafgittools-pr-dmaic-20261023.v1.json) — prova de indexação com SHA observado, estado Draft e limites epistêmicos.
- [Teste do snapshot](../tests/test_rafgittools_pr_dmaic_onepass_v1.py) — assertivas de invariantes e dados, **não** validação de CI nem integração.
- O HEAD observado é histórico, revalide provedor antes de agir. Nunca substituir bootstrap Google Drive, CURRENT_STATE ou receipts.

## Fonte de verdade — ordem de leitura

1. [`RAFGITTOOLS_CURRENT_STATE.md`](RAFGITTOOLS_CURRENT_STATE.md) — estado editorial corrente; reconciliação de 2026-09-28 observada contra `main@8af97a580e535d2015e8211000850e282b031763`.
2. [`STATUS_REPORT.md`](STATUS_REPORT.md) — classificação técnica/evidencial corrente.
3. [`RAFGITTOOLS_ROADMAP_TRUE.md`](RAFGITTOOLS_ROADMAP_TRUE.md) — sequência operacional atual.
4. [`RAFGITTOOLS_DEVELOPMENT_DELIVERY_MAP_V1.md`](RAFGITTOOLS_DEVELOPMENT_DELIVERY_MAP_V1.md) — mapa gate-first de desenvolvimento e entrega.
5. [`architecture/RAFGITTOOLS_DRIVE_CORPUS_START_HERE_V1.md`](architecture/RAFGITTOOLS_DRIVE_CORPUS_START_HERE_V1.md) — Drive privado → corpus 000..050 → SAF → catálogo → GitHub público-safe.
6. [`architecture/RAFGITTOOLS_DRIVE_GITHUB_DELIVERY_ARCHITECTURE_V1.md`](architecture/RAFGITTOOLS_DRIVE_GITHUB_DELIVERY_ARCHITECTURE_V1.md) — Drive/SAF → staging → RafGitFS → GitHub.
7. [`RESPONSIVE_LAYOUT_GATE_V1.md`](RESPONSIVE_LAYOUT_GATE_V1.md) — contrato e limites da responsividade.
8. [`RELEASE_NOTES_NEXT.md`](RELEASE_NOTES_NEXT.md) — notas candidatas, sem equivaler a release receipt.
9. [`CODE_TO_DOC_MAP.md`](CODE_TO_DOC_MAP.md) — roteamento semântico código → documentação.
10. [`URGENCY_GATE_GAP_20260906.md`](URGENCY_GATE_GAP_20260906.md) — snapshot append-only histórico de urgências/gates/gaps.
11. [`RAFGITTOOLS_CODE_REALITY_MATRIX.md`](RAFGITTOOLS_CODE_REALITY_MATRIX.md) — matriz de capacidades; interpretar pelo revision/evidence boundary.
12. [`FIRST_COMPILE_RUN_TRIANGLE.md`](FIRST_COMPILE_RUN_TRIANGLE.md) — contrato source → build → device.
13. [`PENDING_33_ITEMS.md`](PENDING_33_ITEMS.md) — backlog histórico/source-functional; não equivale a runtime.
14. [`canonical/2026-08-14/RAFGITTOOLS_SOURCE_BUILD_EVIDENCE_V1.md`](canonical/2026-08-14/RAFGITTOOLS_SOURCE_BUILD_EVIDENCE_V1.md) — checkpoint BUILD append-only.
15. [`DOCUMENTATION_AUDIT_RECEIPT_2026-09-06.md`](DOCUMENTATION_AUDIT_RECEIPT_2026-09-06.md) — reconciliação histórica de 2026-09-06.
16. [`RAFANDROID_METHOD_V1.md`](RAFANDROID_METHOD_V1.md) — shell autoral de descoberta/orquestração/gates do toolchain Android.
17. [`architecture/SILICON_LIGHT_LOWLEVEL_V1.md`](architecture/SILICON_LIGHT_LOWLEVEL_V1.md) — contrato L0 freestanding e fronteira L0→JNI→Android.
18. [`audit/SESSION_RECONCILIATION_RAFANDROID_SILICON_LIGHT_20260928.md`](audit/SESSION_RECONCILIATION_RAFANDROID_SILICON_LIGHT_20260928.md) — revisão desta sessão, complicações, F_gap/F_next e evidência terminal.
19. [`ci/START_PIPELINE_V1.md`](ci/START_PIPELINE_V1.md) — single-root pipeline ativo incluindo RAFANDROID/Silicon Light.

### Invariante

```text
source != test != build != runtime != device != release
TOKEN_VAZIO != FAIL != PASS
historical receipt != current-head receipt
structured file != current truth when its observed revision is stale
```

Quando houver conflito, prevalece a evidência ligada ao **commit/artefato exato**.

## Estado de `ECOSYSTEM_RUNTIME_STATE.json`

O arquivo raiz `ECOSYSTEM_RUNTIME_STATE.json` foi observado com `observed_at=2026-08-14` e ainda contém a narrativa PR #346/#347. Como esta revisão é estritamente documental, o JSON não foi alterado.

Até regeneração pelo mecanismo apropriado:

```text
ECOSYSTEM_RUNTIME_STATE.json = HISTORICAL_MACHINE_STATE
regeneration on current main = TOKEN_VAZIO_REGEN_REQUIRED
```

Ele não deve ultrapassar `RAFGITTOOLS_CURRENT_STATE.md` ou provider metadata atual na ordem de decisão.

## Núcleos de estado e auditoria

- `RAFGITTOOLS_CURRENT_STATE.md`
- `RAFGITTOOLS_DEVELOPMENT_DELIVERY_MAP_V1.md`
- `architecture/RAFGITTOOLS_DRIVE_CORPUS_START_HERE_V1.md`
- `architecture/RAFGITTOOLS_DRIVE_GITHUB_DELIVERY_ARCHITECTURE_V1.md`
- `RESPONSIVE_LAYOUT_GATE_V1.md`
- `RELEASE_NOTES_NEXT.md`
- `STATUS_REPORT.md`
- `RAFGITTOOLS_ROADMAP_TRUE.md`
- `CODE_TO_DOC_MAP.md`
- `URGENCY_GATE_GAP_20260906.md`
- `RAFGITTOOLS_CODE_REALITY_MATRIX.md`
- `FIRST_COMPILE_RUN_TRIANGLE.md`
- `PENDING_33_ITEMS.md`
- `RAFGITTOOLS_TEST_PLAN.md`
- `RAFGITTOOLS_RELEASE_CHECKLIST.md`
- `RAFGITTOOLS_SECURITY_AUTH_MAP.md`
- `RAFGITTOOLS_GIT_OPERATIONS_MATRIX.md`
- `RAFGITTOOLS_GITHUB_API_MATRIX.md`
- `RAFGITTOOLS_UI_NAVIGATION_MAP.md`
- `RAFGITTOOLS_TERMINAL_STRATEGY.md`
- `RAFGITTOOLS_TERMUX_ARM32_STATUS.md`
- `RAFGITTOOLS_MANUAL_USER.md`
- `RAFGITTOOLS_MANUAL_DEVELOPER.md`
- `TERMUX_AUTH.md`
- `TERMUX_HEALTH_CONTRACT.md`
- `knowledge/README.md`
- `knowledge/VECTRAS_VM_ANDROID_ARCHIVE.md`

## Superfícies reconciliadas em 2026-09-28

- `tools/rafandroid/` — merged; exact-head START #241 PASS.
- `native/silicon_light_v1/` — merged; exact-head START #263 PASS.
- generated minimal Silicon Light JNI/APK fixture — CI PASS; not physical-device proof.
- physical Android and QEMU guest runtime remain typed gaps.

See the session reconciliation document for the full custody chain.

## Novas superfícies que a documentação corrente deve reconhecer

A revisão de 2026-09-06 confirmou em fonte rotas de Repository Governance:

- `RepositoryGovernanceApiService.kt`;
- `RepositoryGovernanceAudit.kt`;
- `RepositoryGovernanceReceiptStore.kt`;
- `RepositoryGovernanceMutationPlan.kt`;
- `RepositoryGovernanceViewModel.kt`;
- `RepositoryGovernanceScreen.kt`;
- testes correspondentes.

Também confirmou o validador fail-closed `scripts/rafaelia_receipt_validator.py` para receipts FNEXT. Essas superfícies estão agora roteadas em `CODE_TO_DOC_MAP.md` e no estado/roadmap atual.

## Checkpoint histórico BUILD — 2026-08-14

```text
commit              = bbdb556a59c06a23cc2f6df6ba0ae7c98466a4fa
Actions run         = 31821491676 PASS
APK SHA-256         = 115b9cb1e71f53f16b2648924a09549b8e5e0b9e453280cab2e7f183a411ebf6
armeabi-v7a         = PRESENT
arm64-v8a           = PRESENT
physical DEVICE     = TOKEN_VAZIO_PHYSICAL_DEVICE_REQUIRED
```

Esse bloco é histórico e commit-bound.

## Política editorial

- documentos em `docs/canonical/<date>/` e receipts históricos são preservados como checkpoints;
- documentos mutáveis de estado devem refletir o source/evidence cut corrente;
- métricas antigas de 288 features são baseline de planejamento, não percentual runtime corrente;
- contagens exatas correntes não auditadas ficam `TOKEN_VAZIO_RECOUNT_REQUIRED`;
- arquivo gerado/machine-readable stale não é corrigido manualmente por prosa; requer regeneração própria;
- nenhuma revisão documental autoriza claim, release ou provider mutation.

## R3

- **F_ok:** índice atual separa estado vivo, snapshots e receipts históricos, roteia as superfícies novas e expõe a seleção determinística do próximo gate sem duplicar autoridade.
- **F_gap:** machine-state regeneration e contagens integrais revision-bound permanecem abertas; seleção de prioridade não fecha o gap selecionado.
- **F_next:** manter a ordem de leitura sincronizada a cada mudança material, usar `NEXT_BEST_GATE` quando houver disputa entre lacunas e preservar `TOKEN_VAZIO` onde a prova não existe.

## RLL branch and presentation atlas

- `navigation/RLL_BRANCH_ATLAS_V1.md` — census, numbered branch taxonomy and fail-closed rename policy.
- `site/rll-atlas/index.html` — repository/family/branch combobox UI.
- `../data/navigation/RLL_BRANCH_ATLAS_SNAPSHOT_20260929.json` — canonical machine-readable snapshot.

## Navegação de trabalho entre IAs

- [Adaptador de despacho de sessão IA V1](AI_SESSION_DISPATCH_ADAPTER_V1.md) — resolve pacotes e papéis do Mapa por pin exato; prova apenas navegação estrutural.
