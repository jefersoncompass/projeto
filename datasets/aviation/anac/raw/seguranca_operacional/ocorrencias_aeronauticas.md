---
title: Ocorrências Aeronáuticas
category: Segurança Operacional
source_page: https://www.gov.br/anac/pt-br/acesso-a-informacao/dados-abertos/areas-de-atuacao/seguranca-operacional/ocorrencias-aeronauticas
direct_download:
  csv: https://sistemas.anac.gov.br/dadosabertos/Seguranca%20Operacional/Ocorrencia/V_OCORRENCIA_AMPLA.csv
  json: https://sistemas.anac.gov.br/dadosabertos/Seguranca%20Operacional/Ocorrencia/V_OCORRENCIA_AMPLA.json
formats: [CSV, JSON]
sizes:
  csv_approx: 4.2 MB
  json_approx: 8.5 MB
last_modified_on_server: 2026-07-17T03:00:00
access_type: público, sem cadastro
last_verified: 2026-07-17
status: confirmado (link direto testado via listagem de diretório)
---

# Ocorrências Aeronáuticas

## Descrição
Registro histórico de ocorrências aeronáuticas no Brasil (acidentes, incidentes graves e outras
ocorrências de segurança operacional) reportadas à ANAC.

## Uso pretendido (RAG)
Fonte para perguntas sobre histórico de segurança operacional: tipos de ocorrência mais comuns,
distribuição por aeronave/operador/região, tendências ao longo do tempo, fatores contribuintes
(quando disponíveis no dataset).

## Observações técnicas
- Arquivo de tamanho médio (CSV ~4.2 MB, JSON ~8.5 MB) — viável baixar por completo, mas indexar
  em RAG provavelmente exige chunking por ocorrência (1 linha = 1 chunk) em vez de indexar o
  arquivo inteiro.
- View nomeada `V_OCORRENCIA_AMPLA` sugere que é uma visão "ampla" (com joins/enriquecimento) —
  útil checar se há uma versão mais "crua"/normalizada em outra pasta do mesmo sistema, se for
  necessário cruzar com outras tabelas.

## Schema real (CSV)
- Encoding: `utf-8-sig` (com BOM), separador `;`, campos entre aspas duplas.
- 1ª linha é metadado (`Atualizado em: <data>`), cabeçalho real começa na 2ª linha.
- Colunas principais: `Numero_da_Ocorrencia`, `Numero_da_Ficha`, `Operador_Padronizado`,
  `Classificacao_da_Ocorrencia`, `Data_da_Ocorrencia`, `Hora_da_Ocorrencia`, `Municipio`, `UF`,
  `Regiao`, `Descricao_do_Tipo`, `ICAO`, `Latitude`, `Longitude`, `Historico` (texto livre,
  narrativa da ocorrência), `Matricula`, `Modelo`, `Nome_do_Fabricante`, `Fase_da_Operacao`,
  `Danos_a_Aeronave`, além de colunas de contagem de lesões por severidade e função a bordo
  (`Lesoes_[Fatais|Graves|Leves]_[Tripulantes|Passageiros|Terceiros]`).
- 5021 registros (na extração de 2026-07-17).

## Processamento
- Script: [`scripts/process_ocorrencias.py`](../../../../../scripts/process_ocorrencias.py).
- Saída: `datasets/aviation/anac/processed/seguranca_operacional/ocorrencias.jsonl`
  (1 chunk por ocorrência; `text` combina resumo estruturado + narrativa de `Historico`).

## Próximos passos
- [x] Baixar `V_OCORRENCIA_AMPLA.csv`.
- [x] Mapear colunas e documentar schema.
- [x] Indexar 1 ocorrência por chunk, com metadados de data/local/tipo para filtro no RAG.
