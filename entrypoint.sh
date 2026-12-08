#!/bin/sh
set -eu

# O que este script faz:
# 1. Valida as variáveis de ambiente e aguarda o banco de dados aceitar
#    conexões (as duas coisas em wait_for_db.py).
# 2. Cria a tabela do banco (flask init-db). Se falhar, o container encerra.
# 3. Executa o comando recebido: o CMD da imagem (gunicorn app:app) ou o que
#    for passado na execução (docker run <imagem> <comando>, ou o `command` do
#    compose). O comando não fica escrito aqui, então trocá-lo não exige
#    gerar outra imagem.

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

# Executa o comando recebido como argumento. Sem argumentos na execução, o
# Docker passa o CMD do Dockerfile (gunicorn app:app); o Gunicorn lê endereço
# e porta do gunicorn.conf.py. O exec troca este shell pelo comando, que vira
# o PID 1 do container e recebe direto os sinais de parada (SIGTERM).
echo "Iniciando: $*"
exec "$@"
