"""Execute com: streamlit run src/app.py"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from dados import carregar_dados, exportar_limpo
from metricas import filtrar, indicadores, receita_mensal, receita_por_categoria, top_cidades
from agente import conversar

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
st.set_page_config(page_title="Data Pilot | DIO", page_icon="📊", layout="wide")
st.markdown("""<style>
.block-container {padding-top: 1.6rem; max-width: 1350px;}
[data-testid="stMetric"] {
    background: rgba(127,127,127,0.07);
    border: 1px solid rgba(127,127,127,0.18);
    border-radius: 12px;
    padding: 14px;
}
[data-testid="stMetricValue"] {color: inherit;}
h1 {letter-spacing: -.04em;}
</style>""", unsafe_allow_html=True)

@st.cache_data
def dados():
    return carregar_dados(ROOT / "data" / "sales.csv")

original = dados()
exportar_limpo(original, ROOT / "data" / "sales_clean.csv")
st.title("Data Pilot")
st.caption("Inteligência de vendas · Python calcula, a IA explica · Desafio DIO")
with st.sidebar:
    st.header("Filtros")
    categorias = sorted(original["categoria"].dropna().unique().tolist())
    categoria = st.selectbox("Categoria", ["Todas"] + categorias)
    filtrar_periodo = st.checkbox("Filtrar por período", value=False, help="Sem filtro temporal, pedidos com datas inválidas ainda contam na taxa de cancelamento.")
    periodo = st.date_input("Período", value=(pd.Timestamp("2025-01-01").date(), pd.Timestamp("2025-12-31").date())) if filtrar_periodo else None
    chave = st.text_input("Chave OpenRouter (opcional se estiver no .env)", type="password")
    st.caption("A chave não é salva no repositório.")
    st.divider()
    st.caption("Dados originais: 30 pedidos (ROOM DIO). Registros sintéticos não incluídos.")

inicio, fim = (str(periodo[0]), str(periodo[1])) if filtrar_periodo and isinstance(periodo, (tuple, list)) and len(periodo)==2 else (None, None)
base = filtrar(original, categoria=categoria, inicio=inicio, fim=fim)
aba_painel, aba_chat = st.tabs(["Painel de vendas", "Converse com os dados"])

def brl(n): return f"R$ {n:,.2f}".replace(",","X").replace(".",",").replace("X",".")

with aba_painel:
    kpis = indicadores(base)
    if not len(base):
        st.warning("Nenhum pedido encontrado para os filtros selecionados.")
    if filtrar_periodo and original["data"].isna().any():
        st.caption("Nota de qualidade: registros com data inválida ficam fora deste período, inclusive do denominador de cancelamento.")
    # Duas colunas mantêm as métricas legíveis mesmo com a barra lateral aberta.
    kpi_a, kpi_b = st.columns(2)
    kpi_a.metric("Receita total", brl(kpis["receita_total"]))
    kpi_b.metric("Pedidos concluídos", kpis["pedidos_concluidos"])
    kpi_c, kpi_d = st.columns(2)
    kpi_c.metric("Ticket médio", brl(kpis["ticket_medio"]))
    kpi_d.metric("Clientes únicos", kpis["clientes_unicos"])

    st.subheader("Receita por mês")
    serie = receita_mensal(base)
    mensal = px.line(serie, x="mes", y="receita", markers=True,
                     labels={"mes": "Mês", "receita": "Receita (R$)"})
    mensal.update_layout(margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(mensal, use_container_width=True)

    st.subheader("Receita por categoria")
    categorias_fig = px.bar(receita_por_categoria(base), x="receita", y="categoria",
                            orientation="h",
                            labels={"receita": "Receita (R$)", "categoria": "Categoria"})
    categorias_fig.update_layout(yaxis={"categoryorder": "total ascending"},
                                 margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(categorias_fig, use_container_width=True)

    st.subheader("Top 5 cidades")
    cidades_fig = px.bar(top_cidades(base), x="receita", y="cidade", orientation="h",
                         labels={"receita": "Receita (R$)", "cidade": "Cidade"})
    cidades_fig.update_layout(yaxis={"categoryorder": "total ascending"},
                              margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(cidades_fig, use_container_width=True)

    st.subheader("Qualidade e operação")
    oper_a, oper_b = st.columns(2)
    oper_a.metric("Taxa de cancelamento (pedidos filtrados)", f'{kpis["taxa_cancelamento"]:.2f}%')
    oper_b.metric("Receita média por cliente", brl(kpis["receita_media_cliente"]))
    st.write("Dados originais (antes dos filtros):", original.attrs.get("qualidade", {}))
    st.divider()
    with st.expander("Entenda os indicadores e a qualidade dos dados"):
        st.markdown("**Receita:** apenas pedidos concluídos. **Ticket médio:** receita / pedidos concluídos. **Cancelamento:** pedidos cancelados / todos os pedidos no filtro. Datas inválidas são excluídas quando há filtro por período.")
        st.dataframe(original.head(30), use_container_width=True, hide_index=True)
    st.download_button("Baixar CSV limpo",(ROOT/"data"/"sales_clean.csv").read_bytes(),"sales_clean.csv","text/csv")

with aba_chat:
    st.subheader("Pergunte sobre suas vendas")
    st.caption("O modelo decide qual ferramenta chamar; o Python calcula a resposta.")
    st.info(f"Contexto aplicado: categoria {categoria}; período {inicio or 'todos'} a {fim or 'todos'}.")
    if "mensagens" not in st.session_state: st.session_state.mensagens = []
    if st.button("Limpar conversa"):
        st.session_state.mensagens=[]
        st.rerun()
    for msg in st.session_state.mensagens:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    pergunta=st.chat_input("Ex.: Qual foi a receita total? Quais cidades venderam mais?")
    if pergunta:
        st.session_state.mensagens.append({"role":"user","content":pergunta})
        with st.chat_message("user"): st.markdown(pergunta)
        with st.chat_message("assistant"):
            with st.spinner("Consultando métricas..."):
                try:
                    # Escopo de filtros aplicado em Python: nenhuma ferramenta acessa linhas fora do painel.
                    resposta,trilha=conversar(base,st.session_state.mensagens,chave=chave or None)
                    st.markdown(resposta)
                    with st.expander("Auditoria: chamadas de ferramentas"):
                        st.json(trilha)
                except Exception as exc:
                    resposta=f"Falha na consulta ao modelo: {exc}. Confira a chave, o modelo gratuito e os limites do OpenRouter."
                    st.error(resposta)
        st.session_state.mensagens.append({"role":"assistant","content":resposta})
