"""Teste E2E real do agente OpenRouter. Não imprime chave nem payload HTTP."""
from pathlib import Path
import json
import os
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from dados import carregar_dados
from metricas import indicadores
from agente import conversar

def main():
    if not os.environ.get("OPENROUTER_API_KEY"):
        print("ERRO: segredo OPENROUTER_API_KEY indisponível. Cadastre-o em Settings > Secrets and variables > Actions.")
        return 2
    base = Path(__file__).resolve().parents[1] / "data" / "sales.csv"
    df = carregar_dados(base)
    esperado = indicadores(df)
    perguntas = [
        ("Qual a receita total de todos os pedidos concluídos? Consulte a ferramenta indicadores.", "receita_total"),
        ("Quantos pedidos foram concluídos? Use a ferramenta indicadores.", "pedidos_concluidos"),
    ]
    relatorio = ["# Teste real com OpenRouter", "", "Teste gerado automaticamente pelo GitHub Actions usando segredo protegido.", "",
                 f"Modelo configurado: `{os.environ.get('OPENROUTER_MODEL','openrouter/free')}`", ""]
    aprovado = 0
    for pergunta, metrica in perguntas:
        try:
            resposta, trilha = conversar(df, [{"role":"user","content":pergunta}])
            validas = [t for t in trilha if t["ferramenta"] == "indicadores" and
                       isinstance(t["resultado"],dict) and "resultado" in t["resultado"] and
                       t["resultado"]["resultado"].get(metrica)==esperado[metrica] and
                       not t["resultado"].get("filtros")]
            ok = bool(validas) and bool(resposta.strip()) and "Limite de chamadas" not in resposta
            relatorio.extend([f"## {metrica}", f"- Pergunta: {pergunta}",
                f"- Ferramentas executadas: {', '.join(t['ferramenta'] for t in trilha) or '(nenhuma)'}",
                f"- Valor esperado e confirmado pelo Python: {esperado[metrica]}",
                f"- Resultado: {'APROVADO' if ok else 'FALHOU'}", ""])
            # Salva apenas texto e métricas, nunca cabeçalhos, chave, requisições ou respostas de erro da API.
            if ok:
                relatorio.append(f"- Resposta do assistente: {resposta[:1000].replace(chr(10), ' ')}")
                relatorio.append("")
                aprovado += 1
            print(f"Consulta {metrica}: {'APROVADA' if ok else 'FALHOU'}; tool_calls={len(trilha)}")
        except Exception as exc:
            # Erros HTTP podem incluir conteúdo retornado pelo provedor: não imprimir a exceção.
            relatorio.extend([f"## {metrica}", f"- Resultado: FALHOU ({type(exc).__name__})", ""])
            print(f"Consulta {metrica}: FALHOU ({type(exc).__name__}); reveja chave, créditos e compatibilidade do modelo.")
    destino = Path("docs/prints/validacao-openrouter.md")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("\n".join(relatorio), encoding="utf-8")
    print(f"Resultado: {aprovado}/{len(perguntas)} consultas reais aprovadas.")
    return 0 if aprovado == len(perguntas) else 1

if __name__ == "__main__":
    raise SystemExit(main())
