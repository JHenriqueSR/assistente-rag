"""Busca lexical (contagem de termos em comum) e busca vetorial (cosseno, pgvector)."""
import re
import time
import unicodedata

from modelo import emb_consulta, vetor_sql

STOPWORDS = set("""a ao aos as com como da das de do dos e em essa esse esta este eu isso
meu minha na nas no nos o os ou para pela pelo por qual quais que se sem ser sao um uma
umas uns""".split())


def termos(texto):
    """Minúsculas, sem acentos, só letras/números/_ e sem palavras muito comuns."""
    t = unicodedata.normalize("NFKD", texto.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return [p for p in re.findall(r"[a-z0-9_]+", t) if p not in STOPWORDS]


def _filtro(capitulo, secao):
    # Só trechos fixos de SQL são montados aqui; os valores vão como parâmetros.
    cond, par = [], []
    if capitulo is not None:
        cond.append("capitulo = %s")
        par.append(capitulo)
    if secao:
        cond.append("secao ILIKE %s")
        par.append(f"%{secao}%")
    return (" WHERE " + " AND ".join(cond) if cond else ""), par


def lexical(con, pergunta, k=5, capitulo=None, secao=None):
    """Pontos = nº de termos diferentes em comum; empate: menor ID."""
    where, par = _filtro(capitulo, secao)
    linhas = con.execute("SELECT id, url, secao, conteudo FROM chunks" + where, par).fetchall()
    q = set(termos(pergunta))
    res = [{"id": i, "url": u, "secao": s, "conteudo": c, "pontos": len(q & set(termos(c)))}
           for i, u, s, c in linhas]
    res = [r for r in res if r["pontos"] > 0]
    return sorted(res, key=lambda r: (-r["pontos"], r["id"]))[:k]


def sql_vetorial(capitulo=None, secao=None):
    where, par = _filtro(capitulo, secao)
    sql = ("SELECT id, url, secao, conteudo, embedding <=> %s::vector AS distancia FROM chunks"
           + where + " ORDER BY distancia LIMIT %s")
    return sql, par


def vetorial(con, pergunta, k=5, capitulo=None, secao=None):
    v = vetor_sql(emb_consulta(pergunta))
    sql, par = sql_vetorial(capitulo, secao)
    return [{"id": i, "url": u, "secao": s, "conteudo": c, "distancia": d, "similaridade": 1 - d}
            for i, u, s, c, d in con.execute(sql, [v, *par, k]).fetchall()]


def mostrar(resultados, completo=False):
    if not resultados:
        print("  (nenhum resultado)")
    for pos, r in enumerate(resultados, 1):
        extra = (f"pontos={r['pontos']}" if "pontos" in r else
                 f"distância={r['distancia']:.4f} similaridade={r['similaridade']:.4f}")
        texto = r["conteudo"] if completo else " ".join(r["conteudo"].split())[:220] + "..."
        print(f"{pos}. [{r['id']}] {extra}\n   {r['url']}\n   {texto}")
