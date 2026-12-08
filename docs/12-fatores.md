# 12-Factor App no ToggleMaster

Leitura do código desta fase (`app.py`, `config.py`, `wait_for_db.py`, `gunicorn.conf.py`, `Dockerfile`, `entrypoint.sh`, `docker-compose.yaml`, `.env.sample`, `requirements.txt`) contra os [12 fatores](https://12factor.net/). A coluna **Situação** diz o que o repositório já faz. A coluna **Ajuste para produção** diz o que falta para um ambiente mais robusto.

| # | Fator | Situação | Ajuste para produção |
|---|---|---|---|
| 1 | Codebase | Um repositório acompanha o monolito. O deploy local e o da EC2 nascem do mesmo código. | Manter um único repositório enquanto a aplicação for um processo só. |
| 2 | Dependencies | `requirements.txt` fixa Flask, Werkzeug, psycopg2-binary e gunicorn. A imagem Docker instala essa lista. | Na EC2, instalar sempre dentro do `venv` a partir desse arquivo, sem pacote solto no sistema. |
| 3 | Config | Toda a configuração vem de variável de ambiente (`DATABASE_URL`, `DB_WAIT_TIMEOUT` e `PORT`), e o `.env.sample` lista todas. O `config.py` valida tudo na inicialização: variável obrigatória ausente, `DATABASE_URL` sem host, banco ou usuário, ou porta inválida impede a aplicação de subir e a mensagem diz qual variável corrigir. O Compose lê os valores do `.env`, que fica fora do Git. | Na EC2 o `.env` fica no disco da instância (com `chmod 600`). O passo seguinte é guardar a senha no AWS Secrets Manager ou no SSM Parameter Store e injetar na subida. |
| 4 | Backing services | O Postgres é um recurso anexado, localizado por uma única string de conexão (`DATABASE_URL`). Trocar o banco do Compose pelo RDS é trocar esse valor, sem mudar código. O `/ready` responde `503` quando o banco ou a tabela `flags` não estão disponíveis, separado do `/health`, que só diz que o processo está de pé. | Tratar o RDS como recurso substituível: endpoint, banco e usuário só no ambiente da EC2. |
| 5 | Build, release, run | A imagem Docker separa build (`pip install`) de execução (`gunicorn`). O comando de execução é o `CMD` da imagem, não fica escrito no `entrypoint.sh`: pode ser trocado na subida sem gerar outra imagem, e porta e ajustes do Gunicorn vêm do ambiente (`gunicorn.conf.py` lê `PORT`; `GUNICORN_CMD_ARGS` para o resto). | O guia da EC2 instala dependências na máquina no momento do deploy. Isso mistura build e run. O caminho alinhado ao fator é publicar a imagem já construída e só injetar config na subida. |
| 6 | Processes | O estado das flags fica na tabela `flags`. O processo da API não guarda flag em memória. | Manter a API sem estado local para poder trocar a instância sem perder dado. |
| 7 | Port binding | O Gunicorn escuta em `0.0.0.0:$PORT` (padrão 5000) e exporta HTTP. O serviço é acessível pelo IP da EC2 sem um servidor web externo. Na imagem Docker a porta interna é fixa em 5000 e o Compose publica no host a porta de `PORT`. | Manter a regra do security group alinhada ao `PORT` (`sg-ec2` libera 5000). |
| 8 | Concurrency | O comando de subida não define workers. O processo atende no modelo padrão de um worker. | Escalar por processo (mais workers ou mais EC2) atrás de um balanceador, quando o MVP passar da validação. |
| 9 | Disposability | O entrypoint espera o banco antes de servir, o que evita subir a API cedo demais. | O Gunicorn em foreground morre com a sessão SSH. Um unit `systemd` (ou o container com política de restart) sobe de novo sozinho e encerra com SIGTERM. |
| 10 | Dev/prod parity | Os dois lados usam Python 3, Flask, Gunicorn e Postgres, e a mesma variável `DATABASE_URL`. | Local sobe API e Postgres no Compose. A entrega sobe Python direto na EC2 e RDS gerenciado. Aproximar os dois usando a mesma imagem nos dois ambientes. |
| 11 | Logs | Mensagens do entrypoint e do Flask saem em stdout/stderr. | Tratar essa saída como stream: journald na EC2 ou o driver de log do container. |
| 12 | Admin processes | `flask init-db` cria a tabela `flags` (`CREATE TABLE IF NOT EXISTS`) como comando separado, rodado uma vez antes da aplicação, fora do entrypoint. No Compose, o serviço `migrate` usa a mesma imagem e a mesma configuração do `app`, só troca o comando; o `app` só sobe se a migração terminar com sucesso. Na EC2 ele é rodado à mão antes do Gunicorn, como manda o README. | Em produção com várias instâncias, rodar a migração como tarefa única (task do ECS, Job do Kubernetes), nunca em cada réplica. Para mudar o esquema de uma tabela existente, adotar uma ferramenta de migração (ex.: Alembic): o `init-db` só cria a tabela se ela não existir. |

## O que a fase já aproveita

Config do banco fora do código, Postgres como backing service, dependências declaradas e HTTP na porta do próprio processo. Isso é o suficiente para o deploy da EC2 falar com o RDS sem alterar `app.py`.

## O que a documentação de produção precisa assumir

Porta e demais parâmetros já vêm só do ambiente e são validados na subida. Faltam o artefato construído uma vez e executado depois, o processo que sobrevive ao logout e o log só em stdout. O diagrama em [arquitetura.md](arquitetura.md) já separa computação e banco. Os três pontos acima são o passo seguinte dentro dessa mesma arquitetura.
