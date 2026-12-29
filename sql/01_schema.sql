CREATE EXTENSION IF NOT EXISTS vector;

DROP TABLE IF EXISTS chunks;
DROP TABLE IF EXISTS config_indexacao;

CREATE TABLE chunks (
    id           text PRIMARY KEY,
    documento    text NOT NULL,
    capitulo     int  NOT NULL,
    titulo       text NOT NULL,
    secao        text NOT NULL,
    parte        int  NOT NULL,
    url          text NOT NULL,
    versao       text NOT NULL,
    coletado_em  date NOT NULL,
    tokens       int  NOT NULL CHECK (tokens <= 320),
    conteudo     text NOT NULL,
    sha256       char(64) NOT NULL UNIQUE,
    embedding    vector(384) NOT NULL
);

CREATE TABLE config_indexacao (
    modelo       text NOT NULL,
    revisao      text NOT NULL,
    max_tokens   int  NOT NULL,
    sobreposicao int  NOT NULL,
    indexado_em  timestamptz NOT NULL DEFAULT now()
);
