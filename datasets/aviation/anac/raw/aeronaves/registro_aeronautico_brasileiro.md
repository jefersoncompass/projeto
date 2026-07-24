---
title: Registro Aeronáutico Brasileiro (RAB)
category: Aeronaves
source_page: https://www.gov.br/anac/pt-br/acesso-a-informacao/dados-abertos/areas-de-atuacao/aeronaves-1/registro-aeronautico-brasileiro
direct_download:
  csv: https://sistemas.anac.gov.br/dadosabertos/Aeronaves/RAB/dados_aeronaves.csv
  json: https://www.gov.br/anac/pt-br/acesso-a-informacao/dados-abertos/areas-de-atuacao/aeronaves-1/registro-aeronautico-brasileiro/registro-aeronautico-brasileiro-formato-json
  xlsx: https://www.gov.br/anac/pt-br/acesso-a-informacao/dados-abertos/areas-de-atuacao/aeronaves-1/registro-aeronautico-brasileiro/registro-aeronautico-brasileiro-formato-xlsx
formats: [CSV, JSON, XLSX]
access_type: público, sem cadastro
last_verified: 2026-07-17
status: confirmado (link direto testado, arquivo grande — não baixado por exceder limite de leitura)
---

# Registro Aeronáutico Brasileiro (RAB)

## Descrição
Base de dados de todas as aeronaves registradas no Brasil junto à ANAC. Inclui informações de
matrícula, fabricante, modelo, categoria, proprietário e situação do registro.

## Uso pretendido (RAG)
Fonte primária para perguntas sobre frota aérea brasileira: quantas aeronaves de um modelo existem,
quem é o operador/proprietário registrado, situação de aeronavegabilidade, distribuição por
fabricante/categoria.

## Observações técnicas
- O arquivo CSV é servido diretamente por `sistemas.anac.gov.br` (redirect 302 a partir do link
  público em gov.br).
- Arquivo grande (excedeu limite de 10 MB para leitura direta via fetch) — recomenda-se download
  via `curl`/`wget` e processamento local antes de indexar em RAG (chunking por linha ou por lote
  de registros, não o arquivo inteiro de uma vez).

## Schema real (CSV)
- Encoding: `utf-8-sig` (com BOM), separador `;`, campos entre aspas duplas.
- 1ª linha é metadado (`Atualizado em: <data>`), cabeçalho real começa na 2ª linha.
- Colunas: `MARCAS` (matrícula/registro), `PROPRIETARIOS` e `OPERADORES` (arrays JSON
  serializados como string, podem ter mais de um registro), `NR_CERT_MATRICULA`, `NR_SERIE`,
  `DS_MODELO`, `NM_FABRICANTE`, `CD_CLS`, `NR_PMD`, `NR_ANO_FABRICACAO`, `DT_VALIDADE_CA`,
  `DS_GRAVAME` (situação do registro/matrícula), `CF_OPERACIONAL` (regulamento, ex. RBAC 91),
  `DS_CATEGORIA_HOMOLOGACAO`, `TP_OPERACAO`, entre outras.
- 34631 registros (na extração de 2026-07-17).
- Arquivo grande (~23 MB) — processado com `chunksize` do pandas, não carregado de uma vez.

## Processamento
- Script: [`scripts/process_rab.py`](../../../../../scripts/process_rab.py).
- Saída: `datasets/aviation/anac/processed/aeronaves/aeronaves.jsonl` (1 chunk por aeronave;
  `PROPRIETARIOS`/`OPERADORES` mantidos como JSON string na metadata, nome do 1º proprietário
  extraído para o texto descritivo).

## Próximos passos
- [x] Baixar `dados_aeronaves.csv`.
- [x] Mapear colunas do CSV e documentar o schema.
- [x] Gerar JSONL (1 registro por chunk) para RAG.
