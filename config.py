"""Configuração da aplicação, lida e validada a partir do ambiente.

Toda variável de ambiente usada pela aplicação passa por aqui. A validação
roda no import: se faltar uma variável obrigatória ou se um valor for
inválido, o processo não sobe e a mensagem diz qual variável corrigir.

Isso vale tanto no Docker (o wait_for_db.py importa este módulo antes do
Gunicorn subir) quanto no deploy direto na EC2 (o Gunicorn importa o app.py,
que importa este módulo).
"""

import os

REQUIRED = ("DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD")


class ConfigError(RuntimeError):
    pass


def port(name, default):
    raw = os.getenv(name) or default
    try:
        value = int(raw)
    except ValueError:
        raise ConfigError(f"{name} deve ser um número inteiro, recebido: {raw!r}") from None
    if not 1 <= value <= 65535:
        raise ConfigError(f"{name} deve estar entre 1 e 65535, recebido: {value}")
    return value


def seconds(name, default):
    raw = os.getenv(name) or default
    try:
        value = int(raw)
    except ValueError:
        raise ConfigError(f"{name} deve ser um número inteiro de segundos, recebido: {raw!r}") from None
    if value < 1:
        raise ConfigError(f"{name} deve ser maior que zero, recebido: {value}")
    return value


_missing = [name for name in REQUIRED if not os.getenv(name)]
if _missing:
    raise ConfigError(
        "Variáveis de ambiente obrigatórias ausentes: "
        + ", ".join(_missing)
        + ". Veja o .env.sample."
    )

DB_HOST = os.environ["DB_HOST"]
DB_NAME = os.environ["DB_NAME"]
DB_USER = os.environ["DB_USER"]
DB_PASSWORD = os.environ["DB_PASSWORD"]
DB_PORT = port("DB_PORT", "5432")
DB_WAIT_TIMEOUT = seconds("DB_WAIT_TIMEOUT", "60")

# Porta HTTP da aplicação.
PORT = port("PORT", "5000")
