# Laboratório RAG — dados públicos da ANAC

O projeto usa três fontes como corpus de laboratório: Registro Aeronáutico Brasileiro,
Aeródromos Públicos e Ocorrências Aeronáuticas. Cada linha é uma unidade semântica
independente e, portanto, vira um chunk.

---

## Começando do zero — como rodar na sua máquina

Você recebeu acesso a um projeto de busca inteligente sobre dados públicos da aviação
brasileira (ANAC). O sistema responde perguntas como *"Qual aeroporto atende Rio Branco?"*
ou *"O que ocorreu com a aeronave PPACL?"* combinando busca por palavras exatas e
busca por significado.

### 1. Instale os pré-requisitos

- Python 3.11 ou superior → https://www.python.org/downloads/
- Git → https://git-scm.com/downloads

### 2. Clone o repositório e entre na pasta

```bash
git clone https://github.com/jefersoncompass/projeto.git
cd projeto
```

### 3. Crie o ambiente virtual e instale as dependências

**Windows:**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Linux/Mac:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Gere os índices de busca

```bash
python -m rag.build_index
```

> Na primeira vez ele baixa um modelo de linguagem (~450 MB). Sem GPU demora entre
> 30 e 60 minutos. Se quiser testar antes, use `--lexical-only` para pular os
> embeddings e usar só busca por palavras.

```bash
python -m rag.build_index --lexical-only
```

### 5. Faça uma pergunta

```bash
python -m rag.search "Qual aeroporto público atende Rio Branco?"
python -m rag.search "O que ocorreu com a aeronave PPACL?"
```

### 6. Rode a avaliação completa

```bash
python -m rag.evaluate
```

O resultado aparece no terminal com as métricas e intervalo de confiança. O relatório
detalhado fica em `artifacts/evaluation_report.json`.

### 7. Rode os testes para confirmar que está tudo funcionando

```bash
python -m unittest discover -s tests -v
```

Esperado: **16 testes passando**.

---

## Estrutura do projeto

```
projeto/
├── config/               # Catálogo de documentos (classificação e metadados)
├── datasets/             # Dados brutos e processados da ANAC
├── evaluation/           # 20 perguntas de avaliação com gabarito
├── rag/                  # Código principal (busca, índice, avaliação)
├── scripts/              # Scripts de processamento dos CSVs
├── tests/                # Testes unitários
├── artifacts/            # Gerado localmente (índice, banco, relatório)
└── requirements.txt
```

> `artifacts/index/embeddings.npy` e `artifacts/rag_lab.db` não estão no
> repositório — são gerados pelo `build_index`.

---

## Controles implementados

- catálogo de classificação em `config/document_catalog.json`;
- banco SQLite em `artifacts/rag_lab.db`, com documentos, auditoria e chunks;
- bloqueio de documentos não aprovados antes da indexação;
- filtro de sensibilidade e escopo durante cada mecanismo de busca;
- remoção de nomes e documentos pessoais do texto do RAB enviado ao embedding;
- busca lexical BM25 para códigos e termos exatos;
- busca vetorial multilíngue para perguntas por significado;
- combinação dos cinco melhores de cada busca por RRF;
- resposta extrativa com citação ou abstenção;
- avaliação com 20 perguntas, quatro métricas e intervalo de confiança Wilson 95 %.

O SQLite usa FTS5/BM25 para a busca exata. Os vetores ficam em um arquivo NumPy
associado à posição registrada na tabela `chunks`; essa divisão mantém o laboratório
simples e reproduzível. Em produção, a migração recomendada é PostgreSQL com `pgvector`.

Os três datasets atuais são públicos e aprovados apenas para o laboratório. Para
adicionar material real, o registro deve entrar no catálogo como `pending_review`;
somente um responsável autorizado pode alterá-lo para `approved`.

---

## Classificação de documentos — ordem dos filtros

Todo documento passa por **dois filtros em sequência obrigatória** antes de entrar
no sistema de busca:

### Filtro 1 — Sensibilidade de exportação (ITAR / EAR / PNEMEM)

Campos no catálogo e na tabela `documents`:

| Campo               | Tipo    | Significado                                          |
|---------------------|---------|------------------------------------------------------|
| `itar_controlled`   | boolean | Sujeito ao International Traffic in Arms Regulations |
| `ear_controlled`    | boolean | Sujeito ao Export Administration Regulations         |
| `pnemem_controlled` | boolean | Sujeito ao regime brasileiro PNEMEM                  |

Se **qualquer um** desses campos for `true`, o documento é **rejeitado imediatamente**
e não chega nem ao filtro 2. Isso é implementado em `rag/catalog.py` →
`_export_controlled()`, chamado como primeira verificação dentro de `approved_documents()`.

**Por que a ordem importa:** aplicar esse filtro só depois de já ter buscado e trazido
resultados corre o risco de vazar conteúdo controlado antes da checagem rodar. O filtro
deve estar na fase de seleção do corpus, não como peneira pós-recuperação.

### Filtro 2 — Aprovação e escopo

Só executado para documentos que passaram no filtro 1:

- `ingestion_status` deve ser `"approved"`;
- `access_scopes` deve ter interseção com os escopos solicitados.

---

## Avaliação e limitação estatística

O baseline é medido contra 20 perguntas com resposta conhecida, em quatro métricas.
Cada métrica é reportada com **intervalo de confiança Wilson 95 %** (`ci_low` e
`ci_high` no JSON de saída).

### Por que Wilson e não o intervalo normal?

O intervalo de Wilson é mais preciso quando `n` é pequeno ou a proporção está próxima
de 0 ou 1 — exatamente o caso aqui. O intervalo de Wald (o "normal") pode produzir
limites fora de [0, 1] nesses cenários.

### Limitação importante — 20 perguntas não sustentam garantia de qualidade

Com apenas 20 perguntas, o intervalo de confiança real é muito largo. Um sistema que
acerta 80 % nessas 20 perguntas pode estar, na realidade, acertando entre ~56 % e
~94 % — e não há como distinguir isso com uma amostra tão pequena.

**As 20 perguntas servem como smoke test**: se o sistema tropeça feio nelas, há problema
sério. Mas o número resultante **não deve ser usado para prometer qualidade em produção**.
Para um relatório formal de baseline é necessário um conjunto de centenas de perguntas.

O sistema emite um aviso automático quando `total_questions < 50`.

---

## Adicionar um documento real ao catálogo

```json
{
  "document_id": "meu_manual",
  "title": "Manual Técnico XYZ",
  "document_type": "manual",
  "source_program": "Programa ABC",
  "sensitivity": "restrito",
  "itar_controlled": false,
  "ear_controlled": false,
  "pnemem_controlled": false,
  "ingestion_status": "pending_review",
  "access_scopes": ["restrito"],
  "source_path": "datasets/...",
  "chunk_strategy": "secao",
  "approved_by": null,
  "classification_reason": "Motivo da classificação."
}
```

Defina `itar_controlled`, `ear_controlled` e `pnemem_controlled` corretamente **antes**
de submeter para revisão. Um responsável autorizado muda `ingestion_status` para
`"approved"` após validar os três campos.
