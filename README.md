# Data Pilot — AI-Powered Sales Analytics | DIO

**Dashboard interativo de vendas com agente de IA, consulta em linguagem natural e métricas calculadas em Python.**  
Projeto de portfólio em **Python, Pandas, Streamlit, Plotly, LLM Tool Calling (Function Calling), REST API e GitHub Actions**.

[![Abrir aplicativo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://dio-data-pilot-hugo.streamlit.app/)
[![Python CI](https://github.com/hugo-p-ramalho/dio-data-pilot/actions/workflows/tests.yml/badge.svg)](https://github.com/hugo-p-ramalho/dio-data-pilot/actions/workflows/tests.yml)

**[Testar aplicação online](https://dio-data-pilot-hugo.streamlit.app/)** · **[Ver dashboard](docs/prints/painel.png)** · **[Ver chat real com IA](docs/prints/conversa.png)** · **[Testes automatizados](https://github.com/hugo-p-ramalho/dio-data-pilot/actions)**

> **Problema:** dashboards tradicionais exigem que usuários saibam navegar por indicadores e filtros para responder perguntas sobre vendas.  
> **Solução:** um painel de BI acompanhado de um agente que interpreta perguntas em português, escolhe uma função de análise e devolve resultados calculados no Pandas. **O LLM não calcula as métricas nem recebe o CSV bruto.**

## Demonstração

| Dashboard de vendas | Chat com OpenRouter e ferramentas Python |
|---|---|
| ![Dashboard Streamlit](docs/prints/painel.png) | ![Conversa real com IA](docs/prints/conversa.png) |

**Experimente:** “Qual a receita total dos pedidos concluídos?” ou “Quais cidades têm maior faturamento?”

A aplicação pública disponibiliza o dashboard sem chave. O chat requer uma chave pessoal do OpenRouter, informada no campo protegido do aplicativo (não compartilhe sua chave nem a publique).

## Impacto técnico — o que este projeto demonstra

| Competência | Evidência verificável |
|---|---|
| **Data Cleaning / Data Quality** | Pipeline Pandas para datas, normalização de status, valores, duplicatas e exportação CSV. |
| **Business Intelligence / KPIs** | Receita, pedidos, ticket médio, clientes únicos, cancelamentos e receita média por cliente. |
| **Data Visualization / Analytics** | Gráficos Plotly e filtros de período/categoria no Streamlit. |
| **Generative AI / LLM / Tool Calling** | Integração HTTP com OpenRouter: modelo escolhe funções e Python calcula os valores. |
| **AI Reliability / Auditability** | Lista explícita de ferramentas, validação de argumentos e trilha de execução exibida no chat. |
| **Software Engineering / Testing / CI** | Pytest, teste de renderização Streamlit, integração simulada do agente e GitHub Actions. |
| **End-to-End Validation** | Duas consultas reais ao OpenRouter verificadas contra resultados Python; capturas reais do painel e chat. |

**Escopo e limites:** é uma demonstração educacional com **30 registros de vendas de 2025**, compartilhados na ROOM da DIO. Não representa operações comerciais reais, uma infraestrutura de produção ou um benchmark estatístico. O modelo gratuito pode variar em disponibilidade e suporte a ferramentas.

## Arquitetura — Python calcula; o LLM explica

```text
data/sales.csv
     │
     ▼
src/dados.py ──► limpeza / validação / sales_clean.csv
     │
     ▼
src/metricas.py ──► funções determinísticas de indicadores
     │                                │
     ├──► src/app.py / Streamlit       │
     │        └──► gráficos Plotly     │
     │                                │
     └──► src/agente.py / OpenRouter   │
                  │                   │
       pergunta em português          │
                  ▼                   │
       LLM escolhe ferramenta         │
                  ▼                   │
       Python executa função ◄────────┘
                  ▼
       LLM explica o resultado + auditoria
```

O agente é implementado **sem LangChain ou framework de agentes**. O protocolo de *tool calling* é explícito: esquema de ferramentas → chamada do modelo → validação dos parâmetros → execução Python → retorno dos valores ao modelo.

**Melhoria autoral em relação ao enunciado da DIO:** filtros compartilhados entre painel e chat, validação de parâmetros de ferramenta, trilha de auditoria e testes de integração real com o serviço de LLM.

### Ferramentas disponíveis

| Função | Pergunta de negócio |
|---|---|
| `indicadores` | Quanto vendemos? Quantos pedidos foram concluídos? Qual o ticket médio ou a taxa de cancelamento? |
| `receita_mensal` | Como a receita evoluiu por mês? |
| `receita_por_categoria` | Quais categorias geram mais receita? |
| `top_cidades` | Quais cinco cidades têm maior faturamento? |

As ferramentas aceitam os argumentos opcionais `categoria`, `inicio` e `fim` (datas ISO `YYYY-MM-DD`). A base consultada já respeita os filtros selecionados no dashboard.

## Execução local

**Pré-requisito:** Python 3.10 ou superior.

```bash
git clone https://github.com/hugo-p-ramalho/dio-data-pilot.git
cd dio-data-pilot
python -m venv .venv
```

Ative o ambiente virtual: **Windows PowerShell:** `.venv\Scripts\Activate.ps1` · **Linux/macOS:** `source .venv/bin/activate`.

```bash
pip install -r requirements.txt
streamlit run src/app.py
```

Para habilitar a conversa com IA, copie `.env.example` para `.env` e configure `OPENROUTER_API_KEY`. O modelo padrão é `openrouter/free`; verifique se a rota gratuita escolhida suporta ferramentas. O arquivo `.env` está no `.gitignore` e **nunca deve ser enviado ao GitHub**.

O dashboard funciona sem conexão com o OpenRouter. O chat depende de chave válida, rede e disponibilidade do modelo.

## Testes e evidências

```bash
python -m pytest -q
python -m compileall -q src
```

- **CI Python:** testes de tratamento de dados, KPIs, validação do protocolo de ferramentas e execução do Streamlit com `AppTest`.
- **Integração OpenRouter real:** `scripts/smoke_openrouter.py` e `.github/workflows/openrouter-e2e.yml`. Execução verificada: **2 de 2 consultas aprovadas** usando a ferramenta `indicadores`. [Abrir execução](https://github.com/hugo-p-ramalho/dio-data-pilot/actions/runs/49585048390).
- **Evidência visual autêntica:** `docs/prints/painel.png` e `docs/prints/conversa.png`, produzidas por navegador automatizado nos workflows do projeto.
- **CI atual:** [GitHub Actions](https://github.com/hugo-p-ramalho/dio-data-pilot/actions/workflows/tests.yml).

Os testes com `monkeypatch` não consomem créditos; os testes E2E reais são separados e usam um segredo de repositório. Uma aprovação no CI não substitui monitoramento contínuo da disponibilidade do OpenRouter.

## Dados e regras de negócio

A fonte `data/sales.csv` contém 30 pedidos de 2025. O pipeline limpa campos, corrige formatos de status, remove duplicações por pedido, converte preço/quantidade e calcula `receita = quantidade × preco_unitario`. O arquivo tratado pode ser exportado com separador `;` e decimal `,`.

- **Receita, ticket médio e clientes únicos:** consideram apenas pedidos concluídos.
- **Taxa de cancelamento:** pedidos cancelados divididos pelo total de pedidos presentes no filtro.
- **Qualidade:** um pedido cancelado tem data inválida. O filtro temporal começa desativado para preservar a base completa; ao ativá-lo, esse pedido sai do recorte e o aplicativo informa a limitação.

## Estrutura do repositório

```text
dio-data-pilot/
├── .github/workflows/
│   ├── tests.yml                 # CI Python
│   ├── openrouter-e2e.yml        # API e tool calling reais
│   ├── screenshot.yml            # captura real do dashboard
│   └── conversa-screenshot.yml   # captura real do chat
├── data/sales.csv
├── docs/prints/
│   ├── painel.png
│   ├── conversa.png
│   └── README.md
├── scripts/smoke_openrouter.py
├── src/
│   ├── app.py
│   ├── agente.py
│   ├── dados.py
│   └── metricas.py
├── tests/
│   ├── test_pipeline.py
│   ├── test_agente.py
│   └── test_streamlit.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Tecnologias e palavras-chave

**Python · Pandas · Data Analysis · Data Cleaning · Data Quality · Sales Analytics · Business Intelligence (BI) · KPI · Data Visualization · Streamlit · Plotly · Generative AI · Large Language Models (LLM) · AI Agents · Function Calling / Tool Calling · OpenRouter API · REST API · Prompt Engineering · Deterministic Metrics · Pytest · End-to-End Testing · CI/CD · GitHub Actions · Git · GitHub.**

São tecnologias e conceitos efetivamente utilizados ou demonstrados no projeto; **não** há alegações de uso de SQL, cloud data warehouse, RAG, fine-tuning, MLOps ou arquitetura em produção.

## Origem e créditos

Projeto autoral de portfólio a partir do **Desafio de Projeto Data Pilot — DIO**, com a amostra educacional de dados divulgada na ROOM da comunidade. O [DIO Agent](https://github.com/digitalinnovationone/dio-agent) foi consultado como referência de aprendizagem, mas **não é o código-base da aplicação**.
