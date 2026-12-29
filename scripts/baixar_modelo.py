"""Baixa o multilingual-e5-small (ONNX int8) e monta a pasta modelos/e5-small."""
import hashlib
import io
import shutil
import tarfile
import urllib.request
from pathlib import Path

URL = "https://registry.npmjs.org/dsh-plugin-discover-model/-/dsh-plugin-discover-model-0.1.0.tgz"
DESTINO = Path(__file__).resolve().parent.parent / "modelos" / "e5-small"

print("Baixando o modelo (cerca de 130 MB)...")
dados = urllib.request.urlopen(URL, timeout=600).read()
(DESTINO / "onnx").mkdir(parents=True, exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(dados), mode="r:gz") as tar:
    for nome in ["config.json", "tokenizer.json", "tokenizer_config.json",
                 "special_tokens_map.json", "model_quantized.onnx"]:
        alvo = DESTINO / ("onnx/" + nome if nome.endswith(".onnx") else nome)
        with tar.extractfile("package/" + nome) as origem, open(alvo, "wb") as saida:
            shutil.copyfileobj(origem, saida)
sha = hashlib.sha256((DESTINO / "onnx" / "model_quantized.onnx").read_bytes()).hexdigest()
if not sha.startswith("f80102d3f2a1229f"):
    raise SystemExit("Arquivo do modelo diferente do esperado: " + sha)
print("Modelo pronto em", DESTINO)
