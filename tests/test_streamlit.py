"""Teste de renderização real do script Streamlit, sem credenciais."""
from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_dashboard_renderiza_sem_api_key(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    arquivo = Path(__file__).resolve().parents[1] / "src" / "app.py"
    app = AppTest.from_file(str(arquivo), default_timeout=35).run()
    assert len(app.exception) == 0, [str(e.message) for e in app.exception]
    metricas = {m.label: m.value for m in app.metric}
    assert metricas["Receita total"] == "R$ 64.515,93"
    assert metricas["Pedidos concluídos"] == "27"
    assert metricas["Taxa de cancelamento (pedidos filtrados)"] == "10.00%"
