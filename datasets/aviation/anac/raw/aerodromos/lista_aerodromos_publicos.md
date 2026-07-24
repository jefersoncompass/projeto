---
title: Lista de Aeródromos de Uso Públicos (V2)
category: Aeródromos
source_page: https://www.gov.br/anac/pt-br/acesso-a-informacao/dados-abertos/areas-de-atuacao/aerodromos/aerodromos-publicos/lista-de-aerodromos-publicos
direct_download:
  csv: https://sistemas.anac.gov.br/dadosabertos/Aerodromos/Aer%C3%B3dromos%20P%C3%BAblicos/Lista%20de%20aer%C3%B3dromos%20p%C3%BAblicos/AerodromosPublicos.csv
  json: https://sistemas.anac.gov.br/dadosabertos/Aerodromos/Aer%C3%B3dromos%20P%C3%BAblicos/Lista%20de%20aer%C3%B3dromos%20p%C3%BAblicos/AerodromosPublicos.json
  xls: https://sistemas.anac.gov.br/dadosabertos/Aerodromos/Aer%C3%B3dromos%20P%C3%BAblicos/Lista%20de%20aer%C3%B3dromos%20p%C3%BAblicos/AerodromosPublicos.xls
formats: [CSV, JSON, XLS]
sizes:
  csv: 100440 bytes
  json: 346804 bytes
  xls: 100440 bytes
last_modified_on_server: 2026-07-15T03:01:00
access_type: público, sem cadastro
last_verified: 2026-07-17
status: confirmado (link direto testado via listagem de diretório)
---

# Lista de Aeródromos de Uso Públicos (V2)

## Descrição
Cadastro de todos os aeródromos de uso público no Brasil (aeroportos e aeródromos abertos ao
público em geral), mantido pela ANAC.

## Uso pretendido (RAG)
Fonte para perguntas sobre localização, características e situação de aeródromos públicos
brasileiros: onde uma aeronave pode operar publicamente, código OACI/IATA, município, UF,
tipo de operação permitida.

## Observações técnicas
- Arquivo pequeno (~100 KB em CSV, ~340 KB em JSON) — viável baixar e indexar por completo.
- Atualizado no servidor em 15-jul-2026.

## Schema real (CSV)
- Encoding: `latin-1`, separador `;`, sem BOM.
- 1ª linha é metadado (`Atualizado em: <data>`), cabeçalho real começa na 2ª linha.
- Colunas: `Código OACI`, `CIAD`, `Nome`, `Município`, `UF`, `Município Servido`, `UF Servido`,
  `LATGEOPOINT`, `LONGEOPOINT`, `Latitude`, `Longitude`, `Altitude`, `Operação Diurna`,
  `Operação Noturna`, `Situação`, `Validade do Registro`, `Portaria de Registro`, `Link Portaria`.
- 496 registros (na extração de 2026-07-17).

## Processamento
- Script: [`scripts/process_aerodromos.py`](../../../../../scripts/process_aerodromos.py).
- Saída: `datasets/aviation/anac/processed/aerodromos/aerodromos.jsonl` (1 chunk por aeródromo,
  campo `text` descritivo + `metadata` com todas as colunas não vazias).

## Próximos passos
- [x] Baixar `AerodromosPublicos.csv`.
- [x] Mapear colunas e documentar schema.
- [x] Gerar JSONL (1 registro por chunk) para RAG.
