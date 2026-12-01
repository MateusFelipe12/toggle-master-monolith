#!/bin/sh
set -eu

# O que este script faz:
# 1. Valida as variáveis de ambiente e aguarda o banco de dados aceitar
#    conexões (as duas coisas em wait_for_db.py).
# 2. Executa o comando de inicialização do banco de dados.
# 3. Inicia o servidor Gunicorn na porta definida em PORT.

# Valida a configuração (via config.py) e aguarda o banco de dados ficar
# disponível (loop e timeout em wait_for_db.py). Se faltar uma variável ou o
# banco não subir dentro de DB_WAIT_TIMEOUT, o script falha e o `set -e`
# encerra o container.
python wait_for_db.py

echo "Banco de dados disponível!"

# Executa o comando de inicialização/migração do banco de dados (se existir)
if command -v flask >/dev/null 2>&1; then
  echo "Executando a inicialização do banco de dados..."
  flask init-db || true
fi

# Inicia a aplicação principal (Gunicorn). PORT vazia usa o padrão 5000,
# igual ao config.py.
echo "Iniciando o servidor Gunicorn..."
exec gunicorn --bind "0.0.0.0:${PORT:-5000}" app:app
