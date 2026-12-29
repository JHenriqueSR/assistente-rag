"""Carrega o E5 pelo Sentence Transformers (backend ONNX) e gera embeddings."""
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from config import DIR_MODELO


@lru_cache(maxsize=1)
def modelo() -> SentenceTransformer:
    if not (DIR_MODELO / "onnx" / "model_quantized.onnx").exists():
        raise SystemExit("Modelo não encontrado. Rode: python scripts/baixar_modelo.py")
    m = SentenceTransformer(str(DIR_MODELO), backend="onnx", device="cpu",
                            model_kwargs={"file_name": "onnx/model_quantized.onnx"})
    m.max_seq_length = 512
    return m


def _codificar(textos):
    return modelo().encode(textos, normalize_embeddings=True, batch_size=16)


def emb_passagens(textos):
    return _codificar(["passage: " + t for t in textos])


def emb_consulta(pergunta):
    return _codificar(["query: " + pergunta])[0]


def vetor_sql(v) -> str:
    return "[" + ",".join(f"{x:.8f}" for x in v) + "]"
