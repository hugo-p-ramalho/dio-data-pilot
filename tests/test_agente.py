"""Testes do protocolo de tool calling sem custo de API."""
import sys
from pathlib import Path
from unittest.mock import Mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from dados import carregar_dados
from agente import executar, conversar

CSV = Path(__file__).resolve().parents[1] / "data" / "sales.csv"

def test_invalid_tool_name():
    assert "erro" in executar(carregar_dados(CSV), "ferramenta_fake", {})

def test_invalid_dates():
    df = carregar_dados(CSV)
    for args in ({"inicio":"2025-02-31"}, {"inicio":"2025-12-31","fim":"2025-01-01"}, {"inicio":123}):
        assert "erro" in executar(df, "indicadores", args)

def test_tool_call_response(monkeypatch):
    df = carregar_dados(CSV)
    seen = []
    def fake_post(url, headers, json, timeout):
        seen.append(json)
        r = Mock()
        r.raise_for_status.return_value = None
        if len(seen) == 1:
            r.json.return_value = {"choices":[{"message":{"role":"assistant","content":None,"tool_calls":[{"id":"call_1","type":"function","function":{"name":"indicadores","arguments":"{\"categoria\":\"Eletrônicos\"}"}}]}}]}
        else:
            assert any(m.get("role") == "tool" and '"receita_total"' in m.get("content", "") for m in json["messages"])
            r.json.return_value = {"choices":[{"message":{"role":"assistant","content":"Resultado calculado."}}]}
        return r
    monkeypatch.setattr("agente.requests.post", fake_post)
    resposta, trilha = conversar(df, [{"role":"user", "content":"Receita eletrônicos?"}], chave="teste")
    assert resposta == "Resultado calculado."
    assert trilha[0]["resultado"]["resultado"]["pedidos_concluidos"] == 4
    assert len(seen) == 2

def test_no_tools_no_unverified_metrics(monkeypatch):
    r = Mock()
    r.raise_for_status.return_value = None
    r.json.return_value = {"choices":[{"message":{"content":"A receita é R$ 999999."}}]}
    monkeypatch.setattr("agente.requests.post", lambda *args, **kwargs: r)
    response, calls = conversar(carregar_dados(CSV), [{"role":"user", "content":"Receita?"}], chave="teste")
    assert "não chamou nenhuma ferramenta" in response
    assert calls == []
