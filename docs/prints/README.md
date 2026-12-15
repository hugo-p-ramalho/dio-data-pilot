# Evidências reais de funcionamento

## Painel Streamlit

![Painel executado no Chromium](painel.png)

- `painel.png`: captura real obtida executando o Streamlit com Playwright no GitHub Actions (`screenshot.yml`).
- O workflow verificou a receita de R$ 64.515,93 na interface.

## Conversa com IA (OpenRouter)

![Conversa autêntica e ferramentas Python](conversa.png)

- `conversa.png`: captura real de uma pergunta enviada ao aplicativo Streamlit, usando o OpenRouter e a chave armazenada em GitHub Actions Secrets (`conversa-screenshot.yml`).
- O workflow validou a presença de R$ 64.515,93 na resposta antes de gerar a imagem.
- O workflow `openrouter-e2e.yml` também verificou duas consultas reais: `receita_total` e `pedidos_concluidos`, ambas com execução da ferramenta `indicadores` e paridade com o Python.

Nenhuma chave de API está presente nas imagens ou nos arquivos versionados. O provedor/modelo gratuito pode ter limites e oscilações de disponibilidade.
