# RafGitTools — Mobile Execution Middleware Contract V1

## Finalidade

Este contrato transforma o RafGitTools no middleware operacional entre:

```text
ChatGPT -> RafGitTools -> GitHub/Drive -> Termux no celular
        <- interpretação <- receipt, métricas, logs, artefatos
```

Ele não pressupõe que o celular esteja conectado durante a criação do job. O job é criado primeiro, possui uma âncora e só depois pode ser executado por um adaptador Termux/Handle/companion.

## Diretório de job

Cada execução recebe:

```text
RFGT_JOBS/<job_id>/
  job.json
  queue/01_fetch.json
  queue/02_prepare.json
  queue/03_execute.json
  queue/04_measure.json
  queue/05_seal.json
  queue/06_return.json
  input/
  source_refs/
  profiles/
  work/
  metrics/
  logs/
  artifacts/
  receipts/
  results/
```

O diretório não move nem altera a fonte. O conteúdo original é referenciado por caminho, ID, ref, commit e hash. Correções produzem sucessores.

## Fluxo obrigatório

1. RafGitTools cria `job.json` e ancora o predecessor.
2. O executor móvel baixa somente os objetos listados.
3. O perfil `ARM32`, `ARM64` ou `AUTO` é escolhido por evidência do dispositivo.
4. O executor roda comandos limitados, registra argv hash, tempo, retorno, stdout e stderr.
5. O coletor mede CPU, RAM, armazenamento, ABI, kernel, temperatura/energia quando disponível, benchmark, pico de memória e falhas.
6. O selador calcula hashes dos artefatos e encadeia o receipt.
7. O retorno envia cópias para `RFGT_RESULTS/<job_id>/` no Drive, sem mover os originais.
8. RafGitTools faz readback, reconcilia o job e produz `F_ok/F_gap/F_next`.

## O que o contrato resolve

- não depende de uma mensagem futura já estar classificada;
- não exige recálculo total: a âncora é `job_id + predecessor_receipt + manifest_sha256`;
- suporta fila e retomada por etapa;
- separa código, execução, métricas, artefato, evidência e claim;
- permite comparar ARM32, ARM64 e perfis do Termux;
- registra falha, timeout, corrupção e ausência como estados distintos;
- preserva a cadeia de custódia sem mover os 400 GB originais;
- permite incluir Vectra, APK, ELF, ZIPRAF e benchmarks como artefatos separados.

## ZIP autoral e corrupção

O contrato permite um estágio de teste de integridade para ZIP/ZIPRAF, mas não declara recuperação de bits ou tolerância a corrupção automaticamente. Para provar isso, o job deve:

- usar cópia descartável;
- registrar a semente da mutação;
- aplicar mutações controladas;
- recalcular SHA-256/BLAKE3/Ed25519 quando aplicável;
- verificar extração, compilação e reconstrução;
- comparar o resultado com o manifesto;
- emitir PASS_SCOPED, FAIL ou CORRUPTED_ARTIFACT.

Senha, chave AES ou material privado nunca entra em log, manifest ou receipt.

## Estados

`TOKEN_VAZIO`, `BLOCKED_DEVICE`, `NOT_RUN`, `TIMEOUT`, `EXIT_NONZERO`, `HASH_MISMATCH`, `CORRUPTED_ARTIFACT`, `PASS_SCOPED` e `SUPERSEDED` são estados diferentes. Nenhum vira PASS global por conveniência.

## Implementação por camadas

- Camada 1: criador de jobs e fila no RafGitTools.
- Camada 2: adaptador Termux que consome `queue/*.json`.
- Camada 3: coletor de métricas e selador de receipts.
- Camada 4: retorno append-only ao Drive.
- Camada 5: leitor/reconciliador que alimenta Atlas, shards, índices e memória.
- Camada 6: integração Vectra, somente com receipt próprio.

## Gate de fechamento

O job só fecha quando houver:

```text
manifesto + execução + métricas + logs + hashes + receipt + retorno Drive + readback
```

Sem qualquer parte, o estado permanece `BLOCKED`, `NOT_RUN` ou `PASS_SCOPED`.

```text
F_ok   = contrato de middleware, diretório, pipeline e evidência definidos
F_gap  = adaptadores e execução física ainda precisam ser implementados/testados
F_next = implementar criador de job, consumidor Termux e retorno Drive em PRs separados
```
