# Laboratório RAG — dados públicos da ANAC

O projeto usa três fontes como corpus de laboratório: Registro Aeronáutico Brasileiro,
Aeródromos Públicos e Ocorrências Aeronáuticas. Cada linha é uma unidade semântica
independente e, portanto, vira um chunk.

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

| Campo              | Tipo    | Significado                                              |
|--------------------|---------|----------------------------------------------------------|
| `itar_controlled`  | boolean | Sujeito ao International Traffic in Arms Regulations     |
| `ear_controlled`   | boolean | Sujeito ao Export Administration Regulations             |
| `pnemem_controlled`| boolean | Sujeito ao regime brasileiro PNEMEM                      |

Se **qualquer um** desses campos for `true`, o documento é **rejeitado imediatamente**
e não chega nem ao filtro 2. Isso é implementado em `rag/catalog.py` →
`_export_controlled()`, que é chamado como primeira verificação dentro de
`approved_documents()`.

**Por que a ordem importa:** aplicar esse filtro só depois de já ter buscado e
trazido resultados corre o risco de vazar conteúdo controlado antes da checagem
rodar. O filtro deve estar na fase de seleção do corpus, não como peneira
pós-recuperação.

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

O intervalo de Wilson é mais preciso quando `n` é pequeno ou a proporção está
próxima de 0 ou 1 — exatamente o caso aqui. O intervalo de Wald (o "normal")
pode produzir limites fora de [0, 1] nesses cenários.

### Limitação importante — 20 perguntas não sustentam garantia de qualidade

Com apenas 20 perguntas, o intervalo de confiança real é muito largo. Um sistema
que acerta 80 % nessas 20 perguntas pode estar, na realidade, acertando entre
~56 % e ~94 % — e não há como distinguir isso com uma amostra tão pequena.

**As 20 perguntas servem como smoke test**: se o sistema tropeça feio nelas, há
problema sério. Mas o número resultante **não deve ser usado para prometer
qualidade à Embraer**. Para um relatório formal de baseline (Fase 1) é necessário
um conjunto de centenas de perguntas.

O sistema emite um aviso automático quando `total_questions < 50`.

---

## Instalação

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Criar os índices

```powershell
python -m rag.build_index
```

Na primeira execução, o modelo
`paraphrase-multilingual-MiniLM-L12-v2` será baixado. O índice fica em
`artifacts/index/`, que pode ser recriado a qualquer momento.

## Consultar

```powershell
python -m rag.search "Qual aeroporto público atende Rio Branco?"
python -m rag.search "O que ocorreu com a aeronave PRMJZ?"
```

## Executar o baseline

```powershell
python -m rag.evaluate
```

O resumo aparece no terminal com os ICs e, quando aplicável, o aviso de amostra
pequena. O detalhamento completo (incluindo `ci_low`/`ci_high` por métrica) é
salvo em `artifacts/evaluation_report.json`.

## Testes rápidos

```powershell
python -m unittest discover -s tests -v
```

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

Defina `itar_controlled`, `ear_controlled` e `pnemem_controlled` corretamente
**antes** de submeter para revisão. Um responsável autorizado muda
`ingestion_status` para `"approved"` após validar os três campos.
