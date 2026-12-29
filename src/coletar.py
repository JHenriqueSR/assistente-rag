"""Monta o corpus a partir das fontes oficiais que geram docs.python.org/pt-br.

Baixa os .rst (python/cpython) e a tradução (python/python-docs-pt-br) em commits
fixos, gera o HTML com Sphinx e extrai só o texto do artigo (sem menus).
"""
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

import polib
from bs4 import BeautifulSoup, Tag

from config import CAPITULOS, DADOS, URL_BASE, VERSAO

FONTES = {
    "cpython": ("https://github.com/python/cpython", "096a7a6a5d7683234934428ed877ef5c360c3fa1", "Doc/tutorial"),
    "traducao": ("https://github.com/python/python-docs-pt-br", "12b76df52e6f106e8d58fce89aa18795559c2274", "tutorial"),
}


def baixar(tmp, nome):
    url, commit, pasta = FONTES[nome]
    d = tmp / nome
    def git(*a):
        subprocess.run(["git", "-C", str(d), *a], check=True, capture_output=True)
    d.mkdir()
    git("init", "-q")
    git("remote", "add", "origin", url)
    git("sparse-checkout", "set", pasta)
    git("fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", commit)
    git("checkout", "-q", "FETCH_HEAD")
    return d / pasta


def gerar_html(tmp):
    rst, po = baixar(tmp, "cpython"), baixar(tmp, "traducao")
    src = tmp / "src"
    shutil.copytree(rst, src / "tutorial")
    (src / "index.rst").write_text("Raiz\n====\n\n.. toctree::\n\n   tutorial/index\n", "utf-8")
    (src / "conf.py").write_text(
        "language='pt_BR'\nlocale_dirs=['locale']\ngettext_compact=False\n"
        "suppress_warnings=['ref']\n", "utf-8")
    mo = src / "locale" / "pt_BR" / "LC_MESSAGES" / "tutorial"
    mo.mkdir(parents=True)
    for arq in po.glob("*.po"):
        polib.pofile(str(arq)).save_as_mofile(str(mo / (arq.stem + ".mo")))
    subprocess.run([sys.executable, "-m", "sphinx", "-q", "-b", "html", str(src),
                    str(tmp / "html")], check=True, capture_output=True)
    return tmp / "html" / "tutorial"


def blocos_da_secao(sec):
    """Blocos de texto/código da própria seção (subseções ficam separadas)."""
    blocos = []
    for el in sec.children:
        if not isinstance(el, Tag) or el.name in ("section", "h1", "h2", "h3", "h4", "span"):
            continue
        classes = el.get("class") or []
        if "toctree-wrapper" in classes:
            continue
        for nota in el.select(".footnote-reference, a.headerlink"):
            nota.decompose()
        codigos = el.select("pre") if el.name != "pre" else [el]
        marcados = []
        for i, pre in enumerate(codigos):
            marcados.append("```\n" + pre.get_text().rstrip() + "\n```")
            if pre is not el:
                pre.replace_with(f"\n@@{i}@@\n")
        if el.name == "pre":
            blocos.append(marcados[0])
            continue
        itens = el.find_all("li", recursive=False) if el.name in ("ul", "ol") else [el]
        for item in itens:
            partes = item.get_text().split("\n")
            texto = "\n".join(" ".join(p.split()) for p in partes if p.strip())
            for i, c in enumerate(marcados):
                texto = texto.replace(f"@@{i}@@", c)
            if texto:
                blocos.append(("- " if el.name in ("ul", "ol") else "") + texto)
    return blocos


def main():
    with tempfile.TemporaryDirectory() as t:
        html = gerar_html(Path(t))
        secoes, hoje = [], date.today().isoformat()
        for doc, cap in CAPITULOS.items():
            sopa = BeautifulSoup((html / f"{doc}.html").read_text("utf-8"), "html.parser")
            for sec in sopa.select("div[itemprop=articleBody] section, div[role=main] section"):
                h = sec.find(["h1", "h2", "h3", "h4"], recursive=False)
                if not h:
                    continue
                for a in h.select("a.headerlink"):
                    a.decompose()
                titulo = " ".join(h.get_text().split())
                blocos = blocos_da_secao(sec)
                if blocos:
                    secoes.append({
                        "documento": doc, "capitulo": cap, "secao": titulo,
                        "url": f"{URL_BASE}{doc}.html#{sec.get('id')}",
                        "versao": VERSAO, "coletado_em": hoje, "blocos": blocos})
    DADOS.mkdir(exist_ok=True)
    (DADOS / "corpus.json").write_text(json.dumps(secoes, ensure_ascii=False, indent=1), "utf-8")
    manifesto = {
        "coletado_em": hoje, "versao": VERSAO,
        "paginas": [f"{URL_BASE}{d}.html" for d in CAPITULOS],
        "fontes": {k: {"repositorio": v[0], "commit": v[1], "pasta": v[2]} for k, v in FONTES.items()},
        "licenca": {
            "url": "https://docs.python.org/pt-br/3.12/license.html",
            "resumo": "Documentação sob a Python Software Foundation License Version 2; "
                      "exemplos de código também sob a Zero-Clause BSD (0BSD)."},
    }
    (DADOS / "manifesto.json").write_text(json.dumps(manifesto, ensure_ascii=False, indent=2), "utf-8")
    print(len(secoes), "seções salvas em dados/corpus.json")


if __name__ == "__main__":
    main()
