import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from dados import carregar_dados, exportar_limpo
from metricas import indicadores, filtrar, receita_mensal
from agente import executar, TOOLS

ARQUIVO = Path(__file__).resolve().parents[1]/"data"/"sales.csv"

def test_limpeza():
    df=carregar_dados(ARQUIVO)
    assert len(df)==30
    assert set(df.status)=={"concluido","cancelado"}
    assert df.data.isna().sum()==1
    assert int((df.status=="cancelado").sum())==3

def test_receita_exclui_cancelados():
    df=carregar_dados(ARQUIVO)
    k=indicadores(df)
    assert k["pedidos_concluidos"]==27
    assert k["taxa_cancelamento"]==10.0
    assert k["receita_total"]==round(float(df.loc[df.status=="concluido","receita"].sum()),2)
    assert k["ticket_medio"]==round(k["receita_total"]/27,2)

def test_filtro_periodo_categoria():
    df=carregar_dados(ARQUIVO)
    x=filtrar(df,categoria="Eletrônicos",inicio="2025-10-01",fim="2025-10-31")
    assert set(x.pedido_id)=={"PED-0024"}
    assert indicadores(x)["receita_total"]==7349.80

def test_mes_sem_data_invalida():
    df=carregar_dados(ARQUIVO)
    assert not receita_mensal(df).empty
    assert "NaT" not in receita_mensal(df).mes.tolist()

def test_ferramenta_usa_calculo_python():
    df=carregar_dados(ARQUIVO)
    resultado=executar(df,"indicadores",{"categoria":"Eletrônicos"})
    assert resultado["resultado"]["pedidos_concluidos"]==4
    assert len(TOOLS)>=4

def test_csv_limpo(tmp_path):
    df=carregar_dados(ARQUIVO)
    destino=tmp_path/"limpo.csv"
    exportar_limpo(df,destino)
    texto=destino.read_text(encoding="utf-8")
    assert ";" in texto.splitlines()[0]
    assert "189,9" in texto
