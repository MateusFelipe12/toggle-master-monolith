"""Configuração do Gunicorn.

O Gunicorn carrega este arquivo sozinho quando é iniciado na pasta do
projeto (`gunicorn app:app`), então o comando de execução não precisa
repetir endereço nem porta.

A porta vem do config.py, a mesma fonte usada pela aplicação: PORT do
ambiente, validada, com padrão 5000. Assim o padrão e a validação ficam
num lugar só, em vez de repetidos no Dockerfile e no entrypoint.sh.

Outros ajustes de execução (workers, timeout) entram sem gerar outra imagem
pela variável GUNICORN_CMD_ARGS (ex.: GUNICORN_CMD_ARGS="--workers 3"), que
tem prioridade sobre este arquivo.
"""

import sys

try:
    import config as app_config
except RuntimeError as e:
    sys.exit(f"Erro de configuração: {e}")

bind = f"0.0.0.0:{app_config.PORT}"
