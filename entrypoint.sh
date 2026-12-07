#!/bin/sh
set -eu

# O que este script faz:
# 1. Valida as variáveis de ambiente e aguarda o banco de dados aceitar
#    conexões (as duas coisas em wait_for_db.py).
# 2. Cria a tabela do banco (flask init-db). Se falhar, o container encerra.
# 3. Inicia o servidor Gunicorn na porta definida em PORT.

# Valida a configuração (via config.py) e aguarda o banco de dados ficar
# disponível (loop e timeout em wait_for_db.py). Se faltar uma variável ou o
# banco não subir dentro de DB_WAIT_TIMEOUT, o script falha e o `set -e`
# encerra o container.
python wait_for_db.py

echo "Banco de dados disponível!"

# Cria a tabela flags. Se o comando falhar, o `set -e` encerra o container
# em vez de subir a aplicação sem a tabela.
echo "Executando a inicialização do banco de dados..."
flask init-db

# Inicia a aplicação principal (Gunicorn). PORT vazia usa o padrão 5000,
# igual ao config.py.
echo "Iniciando o servidor Gunicorn..."
exec gunicorn --bind "0.0.0.0:${PORT:-5000}" app:app
