# Assistente RAG: tutorial do Python 3.12

PostgreSQL + pgvector, Sentence Transformers e `intfloat/multilingual-e5-small`.

## Como rodar (Python 3.12 e Docker Desktop)

```bash
python -m venv .venv
.venv\Scripts\activate            # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
docker compose up -d
python scripts/baixar_modelo.py   # baixa o modelo uma vez
python src/ingerir.py             # chunks + embeddings no banco
python src/app.py                 # menu da demonstração
```

## Refazer o experimento

```bash
python src/benchmark.py              # exata x HNSW (resultados/benchmark.json)
python src/avaliar.py                # lexical x vetorial e prompts
python relatorio/gerar_relatorio.py  # relatório em PDF
```

A análise escrita no relatório descreve a execução incluída em `resultados/`; latências mudam de
máquina para máquina. A ordem importa: `ingerir`, `benchmark`, `avaliar`.

## Geração com LLM local (opcional)

Instale o Ollama e rode `ollama pull qwen3:4b`. O menu passa a gerar as respostas. Sem Ollama,
o prompt é salvo em `resultados/ultimo_prompt.txt`.
Outra conexão ou modelo: variáveis `RAG_DSN`, `OLLAMA_URL`, `OLLAMA_MODELO`.

## Estrutura

- `src/`: código · `sql/`: esquema e índice · `scripts/`: download do modelo
- `dados/`: corpus, chunks e manifesto de fontes (`python src/coletar.py` refaz a coleta; precisa de git)
- `avaliacao/perguntas.json`: perguntas e rótulos de relevância
- `resultados/`: medições, prompts e respostas · `relatorio/`: relatório

## Licença do corpus

Documentação do Python: PSF License v2 (exemplos também 0BSD).
https://docs.python.org/pt-br/3.12/license.html
