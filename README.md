# Data Pilot | DIO

**[Acessar o aplicativo online (Streamlit Cloud)](https://dio-data-pilot-hugo.streamlit.app/)**

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://dio-data-pilot-hugo.streamlit.app/)

[![Python CI](https://github.com/hugo-p-ramalho/dio-data-pilot/actions/workflows/tests.yml/badge.svg)](https://github.com/hugo-p-ramalho/dio-data-pilot/actions/workflows/tests.yml)

![Captura real do painel Streamlit](docs/prints/painel.png)

![Captura real do chat OpenRouter](docs/prints/conversa.png)

Dashboard de inteligência de vendas em **Python, Pandas, Streamlit e Plotly**, com agente analítico conectado ao **OpenRouter** por *tool calling*, sem framework de agentes.

> **Princípio:** Python calcula. A IA seleciona ferramentas e explica os resultados. O modelo nunca recebe o CSV bruto.

## Funcionalidades

- Painel com receita, pedidos concluídos, ticket médio, clientes únicos e cancelamentos.
- Gráficos interativos: receita mensal, receita por categoria e cinco cidades com maior faturamento.
- Filtros de categoria e período usados tanto no dashboard quanto nas ferramentas do agente.
- Chat com seleção automática de funções Python pelo OpenRouter, incluindo trilha de auditoria.
- Validação de datas, parâmetros, normalização de status e remoção de duplicatas.
- Exportação do CSV limpo, com separador `;` e decimal `,`.
- Testes automatizados e CI com GitHub Actions.

## Dados

A amostra em `data/sales.csv` contém **30 pedidos de 2025**, compartilhados na comunidade ROOM da DIO. É uma amostra educacional, não vendas reais deste portfólio. Contém uma data inválida, espaços extras e variações na grafia de status, propositais para a etapa de limpeza.

As receitas consideram **apenas pedidos concluídos**. A taxa de cancelamento divide pedidos cancelados por todos os pedidos no recorte. Datas inválidas não entram em filtros temporais; portanto a qualidade dos dados é apresentada ao usuário. Não são adicionados registros sintéticos à amostra original.

## Instalação

Requer Python 3.10+.

```bash
git clone https://github.com/hugo-p-ramalho/dio-data-pilot.git
cd dio-data-pilot
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Para habilitar o chat, copie `.env.example` para `.env` e preencha `OPENROUTER_API_KEY` com sua chave. O modelo padrão é `openrouter/free`; confira no OpenRouter se o modelo escolhido suporta tool calling.

```bash
streamlit run src/app.py
```

O painel funciona sem chave; o chat requer acesso válido ao OpenRouter. O modelo gratuito pode ter limites e indisponibilidade.

## Testes

```bash
python -m pytest -q
python -m compileall -q src
```

A integração contínua executa os testes em cada push e pull request, incluindo a renderização do Streamlit via `AppTest` sem chave externa. Os testes do agente simulam a resposta HTTP e não usam créditos do OpenRouter. A captura real do painel foi produzida em uma execução separada do workflow `screenshot.yml`.

## Estrutura

```text
dio-data-pilot/
├── .github/workflows/tests.yml
├── .env.example
├── .gitignore
├── data/sales.csv
├── docs/prints/README.md
├── src/
│   ├── app.py
│   ├── agente.py
│   ├── dados.py
│   └── metricas.py
├── tests/
│   ├── test_pipeline.py
│   └── test_agente.py
├── requirements.txt
└── README.md
```

## Ferramentas do agente

`indicadores`, `receita_mensal`, `receita_por_categoria` e `top_cidades`; todas aceitam `categoria`, `inicio` e `fim` como parâmetros opcionais. A implementação é deliberadamente explícita, usando o endpoint compatível com a API da OpenAI no OpenRouter e despachando funções com nomes permitidos.

**Melhoria autoral:** painel e chat compartilham o filtro selecionado, e cada consulta do chat tem uma trilha de auditoria com ferramenta, argumentos e resultado Python. O usuário pode consultar períodos diferentes dentro do recorte ativo do painel.

## Evidências

As capturas **reais** do painel e do chat estão em `docs/prints/painel.png` e `docs/prints/conversa.png`, produzidas com Streamlit executando no Chromium via GitHub Actions (`screenshot.yml` e `conversa-screenshot.yml`). O teste real `openrouter-e2e.yml` comprovou 2/2 consultas com tool calling e paridade com as métricas Python, usando `OPENROUTER_API_KEY` em Secrets; nenhuma credencial é versionada.

**Qualidade dos dados:** a amostra contém um pedido cancelado com data inválida. Por padrão o filtro de período fica desativado, preservando os 30 pedidos e a taxa de cancelamento de 10%. Ao ativar o filtro de datas, o pedido sem data é excluído explicitamente e o aplicativo avisa sobre essa limitação.

## Créditos

Projeto autoral de portfólio desenvolvido a partir do enunciado **Data Pilot — Desafio de Projeto DIO**, com dados de exemplo compartilhados na ROOM. O projeto [DIO Agent](https://github.com/digitalinnovationone/dio-agent) é um mentor de estudos e não constitui o código-fonte desta aplicação.
