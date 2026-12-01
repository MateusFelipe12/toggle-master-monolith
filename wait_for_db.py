"""Aguarda o PostgreSQL aceitar conexões antes de iniciar a aplicação.

Substitui o `pg_isready` (pacote de sistema postgresql-client) usando o
psycopg2, que já é dependência da aplicação.

Diferente do pg_isready, aqui é feita uma conexão real, então as
credenciais também são validadas. Se o banco não ficar disponível dentro
de DB_WAIT_TIMEOUT segundos (padrão: 60), o script sai com erro em vez de
esperar para sempre.

O `import config` valida todas as variáveis de ambiente antes de qualquer
tentativa de conexão: se faltar alguma, o script falha na hora e diz qual.
"""

import sys
import time
import psycopg2

try:
    import config
except RuntimeError as e:
    print(f"Erro de configuração: {e}", file=sys.stderr)
    sys.exit(1)

print(f"Aguardando o banco de dados em {config.DB_HOST}:{config.DB_PORT}...")

deadline = time.monotonic() + config.DB_WAIT_TIMEOUT

while True:
    try:
        psycopg2.connect(
            host=config.DB_HOST,
            port=config.DB_PORT,
            dbname=config.DB_NAME,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            connect_timeout=3,
        ).close()
        break
    except psycopg2.OperationalError as e:
        if time.monotonic() > deadline:
            print(f"Banco de dados indisponível após {config.DB_WAIT_TIMEOUT}s: {e}", file=sys.stderr)
            sys.exit(1)
        print("Banco de dados indisponível - aguardando...")
        time.sleep(1)
