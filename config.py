"""Configuração da aplicação, lida e validada a partir do ambiente.

Toda variável de ambiente usada pela aplicação passa por aqui. A validação
roda no import: se faltar uma variável obrigatória ou se um valor for
inválido, o processo não sobe e a mensagem diz qual variável corrigir.

Isso vale tanto no Docker (o wait_for_db.py importa este módulo antes do
Gunicorn subir) quanto fora dele, rodando o Gunicorn direto (o Gunicorn
importa o app.py, que importa este módulo).
"""

import os
import pathlib

import psycopg2
from psycopg2.extensions import parse_dsn

DATABASE_URL_FORMAT = "postgresql://usuario:senha@host:porta/banco"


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


def database_url(name):
    """Lê a string de conexão do banco e confere se ela localiza o recurso.

    O parse_dsn usa o mesmo parser do libpq que o psycopg2.connect usa, sem
    abrir conexão: aceita o formato URL (postgresql://...) e o chave=valor, e
    lança ProgrammingError se a sintaxe for inválida. Ele não confere se o
    banco existe nem se a senha está certa; isso fica com o wait_for_db.py.

    Host, banco e usuário são obrigatórios: sem host, o libpq tentaria em
    silêncio um banco local pelo socket Unix; sem banco ou usuário, usaria o
    nome do usuário do sistema operacional.

    As mensagens de erro nunca repetem o valor recebido, porque ele carrega a
    senha.
    """
    raw = os.getenv(name)
    if not raw:
        raise ConfigError(
            f"Variável de ambiente obrigatória ausente: {name}. "
            f"Formato: {DATABASE_URL_FORMAT}. Veja o .env.sample."
        )
    try:
        params = parse_dsn(raw)
    except psycopg2.ProgrammingError:
        raise ConfigError(
            f"{name} não é uma string de conexão válida. Formato: {DATABASE_URL_FORMAT}. "
            "Caracteres especiais na senha precisam ser codificados (ex.: @ vira %40)."
        ) from None
    missing = [key for key in ("host", "dbname", "user") if not params.get(key)]
    if missing:
        raise ConfigError(f"{name} sem {', '.join(missing)}. Formato: {DATABASE_URL_FORMAT}.")
    return raw, params


DATABASE_URL, _db_params = database_url("DATABASE_URL")

# Destino do banco sem credenciais, para as mensagens de log.
DB_TARGET = f"{_db_params['host']}:{_db_params.get('port') or 5432}/{_db_params['dbname']}"

DB_WAIT_TIMEOUT = seconds("DB_WAIT_TIMEOUT", "60")

# Porta HTTP da aplicação.
PORT = port("PORT", "5000")

_version_file = pathlib.Path(__file__).with_name("VERSION")
APP_VERSION = (_version_file.read_text().strip() if _version_file.exists() else "") or "dev"
