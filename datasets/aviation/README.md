# Dataset: Aviação (fontes abertas para RAG)

Catálogo de fontes de dados abertos sobre aviação, organizado para indexação em RAG.
Cada fonte tem um arquivo `.md` próprio com metadados, formato de acesso e status de verificação.

## Fontes incluídas

| Fonte | Status | Acesso | Arquivo |
|---|---|---|---|
| ANAC Dados Abertos (portal geral) | Confirmado | Público, sem cadastro | [anac/anac_dados_abertos.md](anac/anac_dados_abertos.md) |
| Registro Aeronáutico Brasileiro (RAB) | Confirmado, link direto testado | Público, sem cadastro | [anac/raw/aeronaves/registro_aeronautico_brasileiro.md](anac/raw/aeronaves/registro_aeronautico_brasileiro.md) |
| Lista de Aeródromos de Uso Públicos V2 | Confirmado, link direto testado | Público, sem cadastro | [anac/raw/aerodromos/lista_aerodromos_publicos.md](anac/raw/aerodromos/lista_aerodromos_publicos.md) |
| Ocorrências Aeronáuticas | Confirmado, link direto testado | Público, sem cadastro | [anac/raw/seguranca_operacional/ocorrencias_aeronauticas.md](anac/raw/seguranca_operacional/ocorrencias_aeronauticas.md) |

## Fontes deixadas de fora (por decisão do usuário, 2026-07-17)

- **Eurocontrol ADRR** — exige registro e aceite de termos de uso; não documentado ainda.
- **Lista "open-source aviation" (GitHub)** — link não verificado nas buscas realizadas; não documentado para evitar URL inválida/inventada.
- **Benchmark de telemetria UAS/fixed-wing (Nature)** — link não verificado nas buscas realizadas; não documentado pelo mesmo motivo.

Essas três podem ser adicionadas depois: para o GitHub e o benchmark, basta fornecer a URL exata;
para o Eurocontrol ADRR, o cadastro/aceite de termos precisa ser feito manualmente antes da extração dos dados.

## Estrutura de pastas
```
datasets/aviation/
├── README.md                          (este arquivo, catálogo geral)
└── anac/
    ├── anac_dados_abertos.md          (metadados do portal geral)
    └── raw/
        ├── aeronaves/
        │   └── registro_aeronautico_brasileiro.md   (metadados + link direto CSV/JSON/XLSX)
        ├── aerodromos/
        │   └── lista_aerodromos_publicos.md         (metadados + link direto CSV/JSON/XLS)
        └── seguranca_operacional/
            └── ocorrencias_aeronauticas.md           (metadados + link direto CSV/JSON)
```

Os arquivos brutos (CSV/JSON) em si ainda não foram baixados — cada `.md` acima documenta a URL
direta de download confirmada, tamanho aproximado e observações de chunking para RAG. Baixar e
processar esses arquivos é o próximo passo (ver seção "Próximos passos" em cada `.md`).
