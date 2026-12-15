"""Ingestão, padronização e qualidade dos dados de vendas."""
from pathlib import Path
import unicodedata
import pandas as pd

COLUNAS = ["pedido_id", "data", "produto", "categoria", "cliente_id", "cidade", "canal", "quantidade", "preco_unitario", "status"]


def _normalizar(texto):
    texto = str(texto).strip().lower()
    return "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))


def carregar_dados(caminho="data/sales.csv"):
    arquivo = Path(caminho)
    df = pd.read_csv(arquivo, dtype=str, skipinitialspace=True)
    df.columns = df.columns.str.strip()
    ausentes = sorted(set(COLUNAS) - set(df.columns))
    if ausentes:
        raise ValueError(f"Colunas obrigatórias ausentes: {', '.join(ausentes)}")
    df = df[COLUNAS].copy()
    for coluna in ["pedido_id", "produto", "categoria", "cliente_id", "cidade", "canal", "status", "data"]:
        df[coluna] = df[coluna].astype("string").str.strip()
    original = len(df)
    df = df.drop_duplicates(subset=["pedido_id"], keep="first").copy()
    df["status"] = df["status"].map(_normalizar)
    df["status"] = df["status"].replace({"completed":"concluido", "cancelled":"cancelado", "canceled":"cancelado"})
    df["data"] = pd.to_datetime(df["data"], errors="coerce", format="%Y-%m-%d")
    for coluna in ["quantidade", "preco_unitario"]:
        df[coluna] = pd.to_numeric(df[coluna].astype("string").str.replace(",", ".", regex=False), errors="coerce")
    df["receita"] = (df["quantidade"] * df["preco_unitario"]).round(2)
    df.attrs["qualidade"] = {
        "linhas_originais": original,
        "duplicados_removidos": original - len(df),
        "datas_invalidas": int(df["data"].isna().sum()),
        "valores_numericos_invalidos": int(df[["quantidade", "preco_unitario"]].isna().any(axis=1).sum()),
    }
    return df


def exportar_limpo(df, caminho="data/sales_clean.csv"):
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(caminho, sep=";", decimal=",", index=False, date_format="%Y-%m-%d")
