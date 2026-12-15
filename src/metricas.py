"""Métricas determinísticas e auditáveis, calculadas em Python."""
import pandas as pd


def filtrar(df, categoria=None, inicio=None, fim=None):
    dados = df.copy()
    if categoria and str(categoria).lower() not in ("todas", "todos"):
        dados = dados[dados["categoria"].str.casefold() == str(categoria).casefold()]
    if inicio:
        dados = dados[dados["data"] >= pd.Timestamp(inicio)]
    if fim:
        dados = dados[dados["data"] <= pd.Timestamp(fim)]
    return dados


def concluidos(df):
    return df[df["status"] == "concluido"].dropna(subset=["receita"])


def indicadores(df):
    ok = concluidos(df)
    total = float(ok["receita"].sum())
    pedidos = int(ok["pedido_id"].nunique())
    clientes = int(ok["cliente_id"].nunique())
    cancelados = int((df["status"] == "cancelado").sum())
    return {
        "receita_total": round(total, 2),
        "pedidos_concluidos": pedidos,
        "ticket_medio": round(total / pedidos, 2) if pedidos else 0.0,
        "clientes_unicos": clientes,
        "taxa_cancelamento": round(100 * cancelados / len(df), 2) if len(df) else 0.0,
        "receita_media_cliente": round(total / clientes, 2) if clientes else 0.0,
    }


def receita_mensal(df):
    ok = concluidos(df).dropna(subset=["data"]).copy()
    if ok.empty:
        return pd.DataFrame(columns=["mes", "receita"])
    ok["mes"] = ok["data"].dt.strftime("%Y-%m")
    return ok.groupby("mes", as_index=False)["receita"].sum().sort_values("mes")


def receita_por_categoria(df):
    return concluidos(df).groupby("categoria", as_index=False)["receita"].sum().sort_values("receita", ascending=False)


def top_cidades(df, limite=5):
    return concluidos(df).groupby("cidade", as_index=False)["receita"].sum().sort_values("receita", ascending=False).head(limite)
