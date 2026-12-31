# RafGitTools — Extensible Observation Envelope V1

Este contrato registra qualquer informação futura — inclusive não classificável, contraditória ou incompleta — sem exigir uma classe única.

Contrato: `configs/rfgittools-observation-envelope.v1.schema.json`

## Fluxo

```text
mensagem/arquivo -> observação âncora -> características esparsas -> tentativa
                 -> previsão falsificável -> resultado observado -> receipt
```

`observation_id` é a âncora de reconciliação. Eventos append-only usam `event_id` e `parent_event_id`; o índice permite retomar do último receipt e processar só o delta.

## Garantias

- `UNCLASSIFIED`, `MULTI_LABEL` e `CANDIDATE_SET`: nenhuma taxonomia única é obrigatória.
- `features[]`: características namespaced, esparsas e extensíveis; milhões de características devem ser particionadas em shards, nunca num objeto monolítico.
- `unknowns[]`: desconhecido tipado não vira zero, falso ou PASS.
- `attempts[]`, `predictions[]` e `outcomes[]`: intenção, expectativa e fato ficam separados.
- `relations[]`: relações só existem quando tipadas e referenciadas.
- `claim_allowed=false`: registro não promove alegação.
- `raw_payload_ref`: guarda referência mínima; não duplica texto privado por padrão.

Estados de tentativa: `PROPOSED`, `PLANNED`, `RUNNING`, `PASS_SCOPED`, `FAIL`, `BLOCKED`, `NOT_RUN`, `UNKNOWN_TYPED`, `ROLLBACK`.

`PASS_SCOPED` é limitado ao evento, fonte, commit, ambiente e gate registrados.

## Integração

É um adaptador aditivo do control-plane do RafGitTools e mantém `SOURCE != ARTIFACT != EXECUTION != EVIDENCE != CLAIM`. Não substitui o Mapa nem transforma observação em execução de Termux, Firefox ou Vectra.

Antes da promoção, validar identidade, proveniência, privacidade, autoridade, predecessor, falsificador, critério de saída, evidência e rollback. Se faltar algo, manter `UNKNOWN_TYPED`/`TOKEN_VAZIO` e registrar o próximo probe.

## R3

- F_ok: envelope extensível definido.
- F_gap: ingestão no ledger/Room e validação CI ainda não executadas.
- F_next: adicionar teste de schema, idempotência por `event_id` e adaptador de ingestão no próximo PR.
