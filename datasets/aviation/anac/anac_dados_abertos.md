---
title: ANAC Dados Abertos
source_url: https://www.gov.br/anac/pt-br/acesso-a-informacao/dados-abertos
organization: Agência Nacional de Aviação Civil (ANAC) - Brasil
access_type: público, sem necessidade de cadastro
formats: [CSV, JSON]
last_verified: 2026-07-17
status: confirmado
---

# ANAC Dados Abertos

## Descrição
Portal oficial de dados abertos da Agência Nacional de Aviação Civil (ANAC), do governo brasileiro.
Centraliza dados regulatórios e operacionais da aviação civil no Brasil, com objetivo de reduzir
assimetria de informação e apoiar pesquisa científica e inovação.

## Acesso
- Público, sem necessidade de login ou cadastro.
- Ferramentas disponíveis: ANAC DataSearch (consulta direta), painéis gráficos (dashboards),
  planos de dados abertos e FAQ ("Quero Saber").

## Formatos disponíveis
- CSV
- JSON
- Metadados descritivos por conjunto de dados
- Painéis gráficos interativos (visualização, não download bruto)

## Categorias de dados (13 áreas)
1. Aeródromos
2. Aeronaves
3. Certificação e Autorização
4. Gestão Interna
5. Voo e Operações Aéreas
6. Operações de Segurança (Safety)
7. Pessoal
8. Organizações de Manutenção
9. Organizações de Treinamento
10. Operadores Aeroportuários
11. Operadores Aéreos
12. Regulação
13. Fiscalização

## Uso pretendido (RAG)
Boa fonte para contexto regulatório e operacional da aviação civil brasileira: normas, dados de
aeródromos, frota, certificações, segurança operacional e fiscalização. Ideal para perguntas sobre
regulamentação brasileira, procedimentos da ANAC e dados históricos/operacionais do setor no Brasil.

## Próximos passos para popular este dataset
1. Acessar cada uma das 13 categorias no portal e identificar os arquivos CSV/JSON específicos
   relevantes ao caso de uso.
2. Baixar os arquivos brutos para `datasets/aviation/anac/raw/`.
3. Documentar, por arquivo baixado, um resumo de colunas/schema em um `.md` companheiro
   (nome do arquivo, categoria, data de publicação, licença/termos de uso do portal gov.br).
