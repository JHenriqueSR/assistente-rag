"""Compara busca exata x HNSW: EXPLAIN (ANALYZE, BUFFERS), latência e sobreposição top-5."""
import json
import re
import statistics
import time

import psycopg

from buscar import sql_vetorial
from config import DSN, RAIZ, RESULTADOS
from modelo import emb_consulta, vetor_sql

REPETICOES = 30
SQL, _ = sql_vetorial()


def medir(con, vetores):
    tempos, tops = [], {}
    for pid, v in vetores.items():
        for _ in range(3):  # aquecimento
            con.execute(SQL, [v, 5]).fetchall()
        for _ in range(REPETICOES):
            t = time.perf_counter()
            linhas = con.execute(SQL, [v, 5]).fetchall()
            tempos.append((time.perf_counter() - t) * 1000)
        tops[pid] = [x[0] for x in linhas]
    plano = "\n".join(x[0] for x in con.execute(
        "EXPLAIN (ANALYZE, BUFFERS) " + SQL, [next(iter(vetores.values())), 5]).fetchall())
    plano = re.sub(r"'\[.*?\]'::vector", "'[...384 valores...]'::vector", plano)
    return {"mediana_ms": statistics.median(tempos), "usou_hnsw": "chunks_hnsw" in plano,
            "plano": plano, "top5": tops}


def main():
    perguntas = json.loads((RAIZ / "avaliacao" / "perguntas.json").read_text("utf-8"))
    vetores = {p["id"]: vetor_sql(emb_consulta(p["pergunta"])) for p in perguntas}
    saida = {}
    with psycopg.connect(DSN, autocommit=True, prepare_threshold=None) as con:
        con.execute("DROP INDEX IF EXISTS chunks_hnsw")
        con.execute("ANALYZE chunks")
        saida["exata_sem_indice"] = medir(con, vetores)
        con.execute((RAIZ / "sql" / "02_hnsw.sql").read_text("utf-8").split(";")[0])
        con.execute("ANALYZE chunks")
        saida["com_indice_padrao"] = medir(con, vetores)
        con.execute("SET enable_seqscan = off")
        saida["com_indice_forcado"] = medir(con, vetores)
        con.execute("RESET enable_seqscan")
    exato = saida["exata_sem_indice"]["top5"]
    for nome, r in saida.items():
        r["sobreposicao"] = {q: len(set(exato[q]) & set(r["top5"][q])) / 5 for q in exato}
        r["sobreposicao_media"] = statistics.mean(r["sobreposicao"].values())
        print(nome, f"{r['mediana_ms']:.3f} ms", "usou HNSW:", r["usou_hnsw"],
              "sobreposição:", r["sobreposicao_media"])
    RESULTADOS.mkdir(exist_ok=True)
    (RESULTADOS / "benchmark.json").write_text(json.dumps(saida, indent=1, ensure_ascii=False), "utf-8")


if __name__ == "__main__":
    main()
