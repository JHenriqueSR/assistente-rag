"""Experimento: lexical x vetorial (k=3 e 5), Recall@k, MRR, latência e prompts."""
import csv
import json
import statistics
import time

import psycopg

from buscar import lexical, vetorial
from config import DSN, RAIZ, RESULTADOS
from gerar import montar_prompt


def main(repeticoes=10):
    perguntas = json.loads((RAIZ / "avaliacao" / "perguntas.json").read_text("utf-8"))
    (RESULTADOS / "prompts").mkdir(parents=True, exist_ok=True)
    linhas = []
    with psycopg.connect(DSN) as con:
        for p in perguntas:
            for nome, busca in (("lexical", lexical), ("vetorial", vetorial)):
                for k in (3, 5):
                    tempos = []
                    for _ in range(repeticoes):
                        t = time.perf_counter()
                        res = busca(con, p["pergunta"], k)
                        tempos.append((time.perf_counter() - t) * 1000)
                    ids = [r["id"] for r in res]
                    rel = set(p["relevantes"])
                    pos = next((i for i, x in enumerate(ids, 1) if x in rel), 0)
                    linhas.append({
                        "pergunta": p["id"], "categoria": p["categoria"], "metodo": nome, "k": k,
                        "esperados": " ".join(p["relevantes"]), "retornados": " ".join(ids),
                        "relevancia": " ".join("S" if x in rel else "N" for x in ids),
                        "pontos_ou_distancias": " ".join(
                            str(r["pontos"]) if nome == "lexical" else f"{r['distancia']:.4f}"
                            for r in res),
                        "recall": round(len(rel & set(ids)) / len(rel), 3) if rel else "",
                        "pos_primeiro": pos if rel else "",
                        "latencia_ms": round(statistics.median(tempos), 2)})
            prompt = montar_prompt(p["pergunta"], vetorial(con, p["pergunta"], 5))
            (RESULTADOS / "prompts" / f"{p['id']}.txt").write_text(prompt, "utf-8")
    with open(RESULTADOS / "por_pergunta.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=linhas[0])
        w.writeheader()
        w.writerows(linhas)
    resumo = []
    for nome in ("lexical", "vetorial"):
        for k in (3, 5):
            sel = [x for x in linhas if x["metodo"] == nome and x["k"] == k and x["esperados"]]
            resumo.append({
                "metodo": nome, "k": k,
                "recall_medio": statistics.mean(x["recall"] for x in sel),
                "mrr": statistics.mean(1 / x["pos_primeiro"] if x["pos_primeiro"] else 0 for x in sel),
                "latencia_mediana_ms": statistics.median(x["latencia_ms"] for x in sel)})
    (RESULTADOS / "resumo.json").write_text(json.dumps(resumo, indent=1), "utf-8")
    for r in resumo:
        print(r)


if __name__ == "__main__":
    main()
