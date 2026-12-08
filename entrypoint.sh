#!/bin/sh
set -eu

# O que este script faz:
# 1. Valida as variáveis de ambiente e aguarda o banco de dados aceitar
#    conexões (as duas coisas em wait_for_db.py).
# 2. Executa o comando recebido: o CMD da imagem (gunicorn app:app) ou o que
#    for passado na execução (docker run <imagem> <comando>, ou o `command` do
#    compose). O comando não fica escrito aqui, então trocá-lo não exige
#    gerar outra imagem.
#
# O que este script NÃO faz: criar ou migrar o banco (flask init-db). A
# migração é um processo administrativo (fator XII do 12-factor): roda uma vez
# por release, antes da aplicação, e não a cada vez que um container sobe. Se
# ficasse aqui, rodaria de novo a cada reinício do container e, com várias
# instâncias, todas tentariam migrar o banco ao mesmo tempo.
#   - No compose local, quem roda a migração é o serviço `migrate`, que usa
#     esta mesma imagem e este mesmo entrypoint com o comando `flask init-db`.
#   - Fora do compose: docker run --rm <imagem> flask init-db (ou, sem Docker,
#     `flask init-db` antes do Gunicorn, como no README).

# Valida a configuração (via config.py) e aguarda o banco de dados ficar
# disponível (loop e timeout em wait_for_db.py). Se faltar uma variável ou o
# banco não subir dentro de DB_WAIT_TIMEOUT, o script falha e o `set -e`
# encerra o container. Fica aqui (e não só na migração) porque vale para
# qualquer comando: tanto a aplicação quanto a migração precisam do banco.
python wait_for_db.py

echo "Banco de dados disponível!"

# Executa o comando recebido como argumento. Sem argumentos na execução, o
# Docker passa o CMD do Dockerfile (gunicorn app:app); o Gunicorn lê endereço
# e porta do gunicorn.conf.py. O exec troca este shell pelo comando, que vira
# o PID 1 do container e recebe direto os sinais de parada (SIGTERM).
echo "Iniciando: $*"
exec "$@"
