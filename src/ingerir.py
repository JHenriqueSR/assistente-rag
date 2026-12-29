"""Gera chunks e embeddings e grava tudo no PostgreSQL."""
import psycopg

from chunking import gerar_chunks
from config import DSN, MAX_TOKENS, MODELO, RAIZ, REVISAO, SOBREPOSICAO
from modelo import emb_passagens, vetor_sql

COLUNAS = ["id", "documento", "capitulo", "titulo", "secao", "parte", "url", "versao",
           "coletado_em", "tokens", "conteudo", "sha256"]


def main():
    chunks = gerar_chunks()
    vetores = emb_passagens([c["conteudo"] for c in chunks])
    sql = (f"INSERT INTO chunks ({','.join(COLUNAS)},embedding) "
           f"VALUES ({','.join(['%s'] * len(COLUNAS))},%s::vector)")
    with psycopg.connect(DSN) as con:
        con.execute((RAIZ / "sql" / "01_schema.sql").read_text("utf-8"))
        with con.cursor() as cur:
            cur.executemany(sql, [[c[k] for k in COLUNAS] + [vetor_sql(v)]
                                  for c, v in zip(chunks, vetores)])
        con.execute("INSERT INTO config_indexacao (modelo,revisao,max_tokens,sobreposicao) "
                    "VALUES (%s,%s,%s,%s)", (MODELO, REVISAO, MAX_TOKENS, SOBREPOSICAO))
        print(f"{len(chunks)} chunks gravados. Por documento:")
        for doc, n in con.execute("SELECT documento,count(*) FROM chunks GROUP BY 1 ORDER BY 1"):
            print(f"  {doc:15s} {n}")


if __name__ == "__main__":
    main()
