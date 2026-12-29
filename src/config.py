"""Configurações do projeto (podem ser trocadas por variáveis de ambiente)."""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"
RESULTADOS = RAIZ / "resultados"
DIR_MODELO = RAIZ / "modelos" / "e5-small"

DSN = os.getenv("RAG_DSN", "postgresql://rag:rag@localhost:5433/rag")

MODELO = "intfloat/multilingual-e5-small"
REVISAO = "Xenova/multilingual-e5-small@761b726d (ONNX int8, via npm dsh-plugin-discover-model@0.1.0)"
DIMENSOES = 384
MAX_TOKENS = 320
SOBREPOSICAO = 40

VERSAO = "3.12"
URL_BASE = "https://docs.python.org/pt-br/3.12/tutorial/"
CAPITULOS = {  # arquivo: número do capítulo
    "introduction": 3, "controlflow": 4, "datastructures": 5, "modules": 6,
    "inputoutput": 7, "errors": 8, "classes": 9,
}
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODELO = os.getenv("OLLAMA_MODELO", "qwen3:4b")
