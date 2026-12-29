"""Menu de terminal para a demonstração."""
import psycopg

from buscar import lexical, mostrar, vetorial
from config import DSN
from gerar import responder


def main():
    with psycopg.connect(DSN, autocommit=True) as con:
        while True:
            print("\n1) Perguntar (RAG)  2) Comparar lexical x vetorial  "
                  "3) Busca com filtro  0) Sair")
            op = input("> ").strip()
            if op == "0":
                break
            if op not in ("1", "2", "3"):
                continue
            q = input("Pergunta: ").strip()
            if not q:
                continue
            if op == "1":
                responder(con, q)
                continue
            k = 3 if input("top-k (3 ou 5) [5]: ").strip() == "3" else 5
            cap = secao = None
            if op == "3":
                c = input("Capítulo (3 a 9, Enter = todos): ").strip()
                cap = int(c) if c.isdigit() else None
                secao = input("Parte do nome da seção (Enter = todas): ").strip() or None
            else:
                print("\n--- LEXICAL ---")
                mostrar(lexical(con, q, k))
            print("\n--- VETORIAL ---")
            mostrar(vetorial(con, q, k, cap, secao))


if __name__ == "__main__":
    main()
