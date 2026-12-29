"""Divide cada seção em chunks de até 320 tokens (tokenizer do próprio modelo)."""
import hashlib
import json

from config import DADOS, MAX_TOKENS, SOBREPOSICAO
from modelo import modelo


def n_tokens(texto):
    return len(modelo().tokenizer(texto, add_special_tokens=False)["input_ids"])


def cortar_bloco(bloco, limite):
    """Quebra um bloco grande por linhas; linha grande demais é quebrada por palavras."""
    pedacos, atual = [], ""
    for linha in bloco.split("\n"):
        partes = [linha] if n_tokens(linha) <= limite else linha.split(" ")
        sep = "\n" if len(partes) == 1 else " "
        for p in partes:
            novo = atual + sep + p if atual else p
            if atual and n_tokens(novo) > limite:
                pedacos.append(atual)
                atual = p
            else:
                atual = novo
    if atual:
        pedacos.append(atual)
    return pedacos


def cauda(texto, n=SOBREPOSICAO):
    """Últimos n tokens do texto (sobreposição), sem cortar palavras no meio."""
    offs = modelo().tokenizer(texto, add_special_tokens=False,
                              return_offsets_mapping=True)["offset_mapping"]
    if len(offs) <= n:
        return texto
    ini = offs[-n][0]
    while ini < len(texto) and ini > 0 and not texto[ini - 1].isspace():
        ini += 1
    return texto[ini:].strip()


def chunks_da_secao(sec):
    cabecalho = f"[{sec['secao']}]\n"
    limite = MAX_TOKENS - n_tokens(cabecalho) - SOBREPOSICAO - 4
    blocos = []
    for b in sec["blocos"]:
        blocos += [b] if n_tokens(b) <= limite else cortar_bloco(b, limite)
    partes, atual = [], ""
    for b in blocos:
        novo = f"{atual}\n\n{b}" if atual else b
        if atual and n_tokens(novo) > limite:
            partes.append(atual)
            atual = b
        else:
            atual = novo
    if atual:
        partes.append(atual)
    saida = []
    for i, p in enumerate(partes):
        if i:
            p = cauda(partes[i - 1]) + "\n\n" + p
        saida.append(cabecalho + p)
    return saida


def gerar_chunks():
    secoes = json.loads((DADOS / "corpus.json").read_text("utf-8"))
    chunks, vistos, contador = [], set(), {}
    for sec in secoes:
        for parte, conteudo in enumerate(chunks_da_secao(sec), 1):
            sha = hashlib.sha256(conteudo.encode("utf-8")).hexdigest()
            if sha in vistos:
                continue
            vistos.add(sha)
            doc = sec["documento"]
            contador[doc] = contador.get(doc, 0) + 1
            chunks.append({
                "id": f"{doc}-{contador[doc]:03d}", "documento": doc,
                "capitulo": sec["capitulo"], "titulo": "O tutorial de Python",
                "secao": sec["secao"], "parte": parte, "url": sec["url"],
                "versao": sec["versao"], "coletado_em": sec["coletado_em"],
                "tokens": n_tokens(conteudo), "conteudo": conteudo, "sha256": sha})
    with open(DADOS / "chunks.jsonl", "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    return chunks
