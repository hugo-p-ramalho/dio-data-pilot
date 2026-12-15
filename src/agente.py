"""Agente sem framework: LLM escolhe ferramenta, Python executa o cálculo."""
import json
import os
from datetime import datetime
import requests
from metricas import filtrar, indicadores, receita_mensal, receita_por_categoria, top_cidades

BASE_TOOLS = [
    ("indicadores", "Consulta receita total, pedidos concluídos, ticket médio, clientes únicos, taxa de cancelamento e receita média por cliente."),
    ("receita_mensal", "Consulta a série de receitas mensais de pedidos concluídos."),
    ("receita_por_categoria", "Compara receita de pedidos concluídos entre categorias."),
    ("top_cidades", "Consulta as cinco cidades com maior receita de vendas concluídas."),
]
FILTROS = {
    "type": "object",
    "properties": {
        "categoria": {"type":"string", "description":"Categoria exata do CSV; omita para todas as categorias."},
        "inicio": {"type":"string", "description":"Data inicial inclusiva, no formato YYYY-MM-DD."},
        "fim": {"type":"string", "description":"Data final inclusiva, no formato YYYY-MM-DD."},
    }, "additionalProperties": False,
}
TOOLS = [{"type":"function", "function":{"name":nome,"description":descricao,
           "parameters":FILTROS}} for nome,descricao in BASE_TOOLS]
NOMES = {nome for nome,_ in BASE_TOOLS}
SISTEMA = """Você é o assistente analítico do Data Pilot. Responda em português do Brasil.
Nunca invente métricas. Para perguntas sobre vendas use obrigatoriamente as ferramentas.
Use datas no formato YYYY-MM-DD nos argumentos. Se não houver ferramenta que responda,
explique a limitação. Não tente calcular somas ou médias a partir de exemplos.
Não há acesso aos dados brutos; apenas às métricas retornadas por ferramentas Python.
Cite explicitamente o período ou categoria se houver filtros."""


def executar(df, nome, argumentos):
    if nome not in NOMES:
        return {"erro":"Ferramenta desconhecida"}
    try:
        if not isinstance(argumentos, dict):
            raise ValueError("argumentos devem ser um objeto JSON")
        extras = set(argumentos) - {"categoria", "inicio", "fim"}
        if extras:
            raise ValueError(f"Parâmetros desconhecidos: {sorted(extras)}")
        filtros = {k: argumentos[k] for k in ("categoria", "inicio", "fim") if argumentos.get(k)}
        if any(not isinstance(v, str) for v in filtros.values()):
            raise ValueError("filtros devem ser textos")
        for nome_data in ("inicio", "fim"):
            if nome_data in filtros:
                valor = filtros[nome_data]
                if datetime.strptime(valor, "%Y-%m-%d").strftime("%Y-%m-%d") != valor:
                    raise ValueError("datas devem estar no padrão YYYY-MM-DD")
        if filtros.get("inicio") and filtros.get("fim") and filtros["inicio"] > filtros["fim"]:
            raise ValueError("data inicial posterior à final")
        dados = filtrar(df, **filtros)
        if nome == "indicadores": resultado = indicadores(dados)
        elif nome == "receita_mensal": resultado = receita_mensal(dados).to_dict("records")
        elif nome == "receita_por_categoria": resultado = receita_por_categoria(dados).to_dict("records")
        else: resultado = top_cidades(dados).to_dict("records")
        return {"filtros":filtros,"resultado":resultado}
    except (ValueError, TypeError, OverflowError) as exc:
        return {"erro":f"Parâmetros inválidos: {exc}"}


def conversar(df, historico, chave=None, modelo=None):
    chave = chave or os.getenv("OPENROUTER_API_KEY", "")
    modelo = modelo or os.getenv("OPENROUTER_MODEL", "openrouter/free")
    if not chave:
        raise ValueError("Configure OPENROUTER_API_KEY no .env ou na barra lateral.")
    url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/") + "/chat/completions"
    mensagens = [{"role":"system","content":SISTEMA}, *historico]
    trilha = []
    for _ in range(6):
        resposta = requests.post(url, headers={"Authorization":f"Bearer {chave}","Content-Type":"application/json",
                   "HTTP-Referer":"https://github.com/hugo-p-ramalho/dio-data-pilot", "X-Title":"DIO Data Pilot"},
                   json={"model":modelo,"messages":mensagens,"tools":TOOLS,"tool_choice":"auto", "temperature":0},timeout=65)
        resposta.raise_for_status()
        try:
            mensagem = resposta.json()["choices"][0]["message"]
        except (KeyError, IndexError, ValueError, TypeError) as exc:
            raise ValueError("Resposta do provedor inválida ou sem conteúdo") from exc
        chamadas = mensagem.get("tool_calls") or []
        if not chamadas:
            if not trilha:
                return "Não foi possível verificar uma métrica: o modelo não chamou nenhuma ferramenta. Reformule a pergunta.", trilha
            return mensagem.get("content") or "As métricas foram consultadas, mas o modelo não gerou texto.", trilha
        mensagens.append({"role":"assistant","content":mensagem.get("content"),"tool_calls":chamadas})
        for chamada in chamadas:
            fn = chamada["function"]
            try: argumentos = json.loads(fn.get("arguments") or "{}")
            except json.JSONDecodeError:
                argumentos = {"__invalid_json__": True}
            dados = executar(df, fn["name"], argumentos)
            trilha.append({"ferramenta":fn["name"],"argumentos":argumentos,"resultado":dados})
            mensagens.append({"role":"tool","tool_call_id":chamada["id"],"content":json.dumps(dados,ensure_ascii=False)})
    return "Limite de chamadas de ferramentas atingido. Faça uma pergunta mais específica.", trilha
