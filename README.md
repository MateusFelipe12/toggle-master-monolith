# Tech Challenge - Fase 1: Plataforma "ToggleMaster"

Documentação da entrega (arquitetura, 12 fatores e diagrama): [`docs/`](docs/README.md).

Bem-vindo à primeira fase do Tech Challenge do curso de DevOps! Neste projeto, construiremos uma plataforma de *Feature Flag as a Service* chamada **ToggleMaster**.

## 📖 Cenário

A **DevOps Solutions Inc.** precisa de uma forma para que seus times de desenvolvimento possam lançar novas funcionalidades de forma segura e controlada. A solução é o **ToggleMaster**, uma plataforma interna que permitirá ativar ou desativar features em produção sem a necessidade de um novo deploy.

Nesta primeira fase, nosso foco é criar e implantar o MVP (Produto Mínimo Viável) da plataforma, que consiste em uma API monolítica simples para gerenciar as *feature flags*.

## 🎯 Objetivos da Fase 1

O objetivo principal é aplicar os conceitos fundamentais de DevOps e Cloud. Ao final desta fase, você deverá ser capaz de:

- Analisar uma aplicação monolítica e discutir suas vantagens e desvantagens.
- Desenhar uma arquitetura de nuvem inicial para uma aplicação web na AWS.
- Provisionar manualmente recursos essenciais na AWS (VPC, EC2, RDS, Security Groups).
- Realizar o deploy de uma aplicação, configurando a conexão com um banco de dados externo.
- Compreender e aplicar práticas básicas de segurança na AWS (IAM, Security Groups).

## 🛠️ Pré-requisitos

Antes de começar, garanta que você tenha:

- [Docker](https://www.docker.com/products/docker-desktop/) e Docker Compose instalados.
- Uma conta na [AWS Academy](https://awsacademy.instructure.com/) (você também pode usar o [Free Tier](https://aws.amazon.com/free/) para a maioria das tarefas).
- Um cliente de API como [Postman](https://www.postman.com/) ou [Insomnia](https://insomnia.rest/), ou conhecimento em `curl`.

### Instalando o Docker

Escolha o guia para o seu sistema operacional.

#### 🐧 Para Linux (Ubuntu, Debian, CentOS)

O método mais simples é usar o script de conveniência oficial do Docker.

1.  **Baixe o script de instalação:**
    ```bash
    curl -fsSL [https://get.docker.com](https://get.docker.com) -o get-docker.sh
    ```
2.  **Execute o script para instalar o Docker:**
    ```bash
    sudo sh get-docker.sh
    ```
3.  **Adicione seu usuário ao grupo do Docker (Passo Pós-Instalação Importante):**
    Para poder executar comandos `docker` sem precisar usar `sudo` toda vez, adicione seu usuário ao grupo `docker`.
    ```bash
    sudo usermod -aG docker $USER
    ```
    > **Atenção:** Após executar o comando acima, você precisa **fazer logout e login novamente** na sua sessão (ou reiniciar a máquina) para que a alteração tenha efeito.

#### 🪟 Para Windows ou 🍏 Para macOS

A forma recomendada é instalar o **Docker Desktop**, que é uma aplicação gráfica que inclui o Docker Engine, o `docker compose` e outras ferramentas.

1.  Acesse a página oficial e baixe o instalador: **[Docker Desktop](https://www.docker.com/products/docker-desktop/)**
2.  Siga as instruções do instalador gráfico. Ele cuidará de toda a configuração para você.

> **Nota sobre o `docker-compose`:** As versões mais recentes do Docker (instaladas pelos métodos acima) já vêm com o `docker compose` como um plugin. O comando moderno é `docker compose` (com espaço). A versão antiga, `docker-compose` (com hífen), está sendo descontinuada. Este projeto usará a sintaxe moderna.

---

## 🚀 Como Executar Localmente (com Docker)

Para facilitar o desenvolvimento, o projeto está configurado para rodar com Docker Compose. Ele irá subir a aplicação e um banco de dados PostgreSQL com um único comando.

1.  **Clone o repositório:**
    ```bash
    git clone <url-do-seu-repositorio>
    ```

2.  **Navegue até a pasta do projeto:**
    ```bash
    cd toggle-master-monolith
    ```

3.  **Crie o arquivo `.env` com a configuração da aplicação:**
    O `docker-compose.yaml` não guarda a configuração do banco. Ele lê do arquivo `.env` a string de conexão usada pela aplicação (`DATABASE_URL`) e as credenciais do container Postgres local (`POSTGRES_USER`, `POSTGRES_PASSWORD` e `POSTGRES_DB`). O `.env` fica fora do versionamento (está no `.gitignore`). Copie o modelo e ajuste os valores:
    ```bash
    cp .env.sample .env
    ```
    Se alguma variável estiver faltando, o `docker compose` se recusa a subir e diz qual é.


4.  **Construa e inicie os contêineres:**
    ```bash
    docker-compose up --build
    ```

    O contêiner roda o código copiado para a imagem no build, não os arquivos da sua máquina. Depois de alterar o código, rode o comando de novo com `--build` para a mudança aparecer.

    O compose sobe três serviços, nesta ordem:

    | Serviço | O que faz | Quando |
    | :-- | :-- | :-- |
    | `db` | PostgreSQL local | primeiro; os outros esperam o health check dele passar |
    | `migrate` | roda `flask init-db` (cria a tabela `flags`) e **termina** | quando o `db` está saudável |
    | `app` | a API (Gunicorn) | só depois que o `migrate` termina com sucesso |

    O `migrate` usa a mesma imagem e a mesma configuração da aplicação, só com outro comando. Por isso, no log aparece `migrate-1 exited with code 0` e, no `docker compose ps -a`, ele fica como `exited (0)`: é o esperado, a migração rodou e acabou. Se a migração falhar, a aplicação não sobe e o compose mostra `service "migrate" didn't complete successfully`. Para rodar só a migração de novo: `docker compose run --rm migrate`.

5.  **Verifique se a aplicação está no ar:**
    Abra um novo terminal e execute o seguinte comando `curl` (se você mudou `PORT` no `.env`, troque `5000` pela porta escolhida):
    ```bash
    curl http://localhost:5000/health
    ```
    Você deve receber a seguinte resposta:
    ```json
    {
      "status": "ok",
      "version": "dev"
    }
    ```

    O campo `version` mostra de qual commit veio a imagem que está rodando. Num build local ele é `dev`; nas imagens geradas pela pipeline, é o hash do commit.

6.  **Para encerrar a execução:**
    No terminal onde o `docker-compose` está rodando, pressione `Ctrl + C`. Em seguida, para garantir que os contêineres e a rede sejam removidos, execute:
    ```bash
    docker-compose down
    ```

### Endpoints da API

Você pode usar o Postman ou `curl` para interagir com a API rodando localmente (`http://localhost:5000`) ou na sua instância EC2 (`http://<ip-publico-ec2>:5000`).

| Método | Endpoint                    | Body (Exemplo)                           | Descrição                      |
| :----- | :-------------------------- | :--------------------------------------- | :------------------------------- |
| `GET`  | `/health`                   | N/A                                      | *Liveness*: responde `200` enquanto o processo estiver de pé, sem consultar o banco. |
| `GET`  | `/ready`                    | N/A                                      | *Readiness*: responde `200` se o banco aceita conexão e a tabela `flags` existe; senão, `503`. |
| `POST` | `/flags`                    | `{"name": "new-feature", "is_enabled": true}` | Cria uma nova feature flag.      |
| `GET`  | `/flags`                    | N/A                                      | Lista todas as flags existentes. |
| `GET`  | `/flags/<nome-da-flag>`     | N/A                                      | Retorna o status de uma flag.    |
| `PUT`  | `/flags/<nome-da-flag>`     | `{"is_enabled": false}`                  | Atualiza o status de uma flag.   |

#### Exemplos com `curl`

Abra seu terminal e utilize os comandos abaixo para interagir com a API.

**1. Criar uma nova flag (`new-feature`)**
```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"name": "new-feature", "is_enabled": true}' \
  http://localhost:5000/flags
```

**Saída esperada:** 
```bash
{
  "message": "Flag 'new-feature' created successfully"
}
```

**2. Listar todas as flags:**
```bash
curl -X GET http://localhost:5000/flags
```

**Saída esperada:** 
```bash
[
  {
    "is_enabled": true,
    "name": "new-feature"
  }
]
```

**3. Consultar uma flag específica (`new-feature`):**
```bash
curl -X GET http://localhost:5000/flags/new-feature
```

**Saída esperada:** 
```bash
{
  "is_enabled": true,
  "name": "new-feature"
}
```

**4. Atualizar uma flag (desativar a `new-feature`):**
```bash
curl -X PUT \
  -H "Content-Type: application/json" \
  -d '{"is_enabled": false}' \
  http://localhost:5000/flags/new-feature
```

**Saída esperada:** 
```bash
{
  "message": "Flag 'new-feature' updated"
}
```

## 💻 O Desafio

Sua missão é pegar esta aplicação monolítica e implantá-la na AWS. O ambiente local com Docker serve para você entender e testar a aplicação, mas a entrega final deve ser a aplicação rodando na nuvem.

**Suas tarefas são:**

1.  **Análise da Aplicação:** Estude o arquivo `app.py` e os demais arquivos para entender a estrutura básica de como a aplicação funciona, principalmente o `Dockerfile` e `Docker compose`.
2.  **Arquitetura na Nuvem:** Desenhe a arquitetura de implantação e estime os custos.
3.  **Deploy Manual na AWS:** Crie a infraestrutura (EC2, RDS, etc.) e siga o guia de instalação abaixo para implantar a aplicação.

---

## ⚙️ Guia de Instalação e Deploy na EC2

Este guia assume que você já criou uma instância EC2 e um banco de dados RDS, e que consegue se conectar à sua EC2 via SSH.

> **Importante:** Lembre-se de configurar o **Security Group** da sua instância EC2 para permitir tráfego de entrada na porta da aplicação (`5000`, ou a que você definir em `PORT`) e na porta `22` (para o SSH). O Security Group do RDS deve permitir tráfego na porta do banco (`5432`, ou a que estiver na `DATABASE_URL`) vindo do Security Group da sua EC2.

> **Versão do Python:** a aplicação usa **Python 3.9.25** (a mesma versão da imagem do `Dockerfile`), declarado no arquivo `.python-version`. O `requirements.txt` foi gerado para essa versão, então **não use o `python3` do sistema**: ele muda conforme a distribuição e pode quebrar a instalação das dependências. Os passos abaixo usam o [uv](https://docs.astral.sh/uv/), que lê o `.python-version` e instala a versão correta.

Escolha a opção correspondente ao sistema operacional da sua instância EC2.

### Opção A: Para Amazon Linux 2 ou Amazon Linux 2023

1.  **Atualize o sistema e instale as ferramentas:**
    ```bash
    sudo yum update -y
    sudo yum install -y git
    ```

2.  **Clone o repositório do seu projeto:**
    ```bash
    git clone <url-do-seu-repositorio>
    cd toggle-master-monolith
    ```

3.  **Instale o `uv` e crie o ambiente virtual com a versão correta do Python:**
    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    source $HOME/.local/bin/env
    uv venv venv
    source venv/bin/activate
    python --version    # deve mostrar Python 3.9.25
    ```

4.  **Instale as dependências da aplicação:**
    ```bash
    uv pip install -r requirements.txt
    ```

### Opção B: Para Ubuntu Server 20.04 / 22.04 LTS

1.  **Atualize o sistema e instale as ferramentas:**
    ```bash
    sudo apt update && sudo apt upgrade -y
    sudo apt install -y git curl
    ```

2.  **Clone o repositório do seu projeto:**
    ```bash
    git clone <url-do-seu-repositorio>
    cd toggle-master-monolith
    ```

3.  **Instale o `uv` e crie o ambiente virtual com a versão correta do Python:**
    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    source $HOME/.local/bin/env
    uv venv venv
    source venv/bin/activate
    python --version    # deve mostrar Python 3.9.25
    ```

4.  **Instale as dependências da aplicação:**
    ```bash
    # O venv criado pelo uv não inclui o pip; use o "uv pip".
    uv pip install -r requirements.txt
    ```

---

### Executando a Aplicação (Comandos iguais para ambos os sistemas)

Após instalar as dependências, siga estes passos para configurar e rodar a aplicação.

1.  **Configure as variáveis de ambiente:**
    A aplicação lê toda a configuração do ambiente, e o arquivo `.env.sample` lista todas as variáveis. Copie o modelo, edite o `.env` (com `nano .env` ou `vi .env`) preenchendo os dados do seu RDS e carregue o arquivo no terminal:

    ```bash
    cp .env.sample .env
    chmod 600 .env    # só o seu usuário consegue ler o arquivo
    # edite o .env: troque a DATABASE_URL pelos dados do RDS e apague o bloco POSTGRES_*
    set -a; . ./.env; set +a
    ```

    O `set -a` faz o shell exportar todas as variáveis lidas do arquivo, como se cada linha tivesse um `export`. Elas valem só para a sessão atual do terminal: ao abrir uma nova sessão SSH, rode o `set -a; . ./.env; set +a` de novo.

    | Variável | Obrigatória | Valor na EC2 |
    | :-- | :-- | :-- |
    | `DATABASE_URL` | sim | `postgresql://usuario:senha@endpoint-do-rds:5432/banco` |
    | `PORT` | não (padrão `5000`) | Porta HTTP da aplicação |

    Caracteres especiais na senha precisam ser codificados na URL (`@` vira `%40`). As variáveis `POSTGRES_*` e o `DB_WAIT_TIMEOUT` também estão no `.env.sample`, mas só são usados no Docker.

    > **⚠️ AVISO DE SEGURANÇA:** O `.env` está no `.gitignore` e nunca deve ser commitado. **NUNCA** salve suas senhas e endpoints diretamente no código ou em arquivos versionados no Git!

    Se faltar uma variável obrigatória (ou a `DATABASE_URL` estiver incompleta, ou uma porta tiver valor inválido), a aplicação não sobe: o Gunicorn encerra antes de abrir a porta, com uma mensagem `Erro de configuração: ...` que diz qual variável corrigir.

2.  **Crie a tabela no banco:**
    Antes da primeira subida, crie a tabela `flags` no RDS. O comando pode ser repetido sem risco, porque só cria a tabela se ela não existir:

    ```bash
    flask init-db
    ```

    Se der certo, a última linha é `Tabela 'flags' inicializada com sucesso.`. Se falhar, o comando mostra `Error: Falha ao inicializar o banco de dados: ...` com o motivo e sai com erro. Nesse caso, corrija o problema antes de subir a aplicação, porque sem a tabela toda requisição às flags falha.

3.  **Inicie a aplicação com Gunicorn:**
    Gunicorn é um servidor WSGI recomendado para produção. O comando `0.0.0.0` faz com que a aplicação escute em todas as interfaces de rede da EC2, tornando-a acessível publicamente.

    ```bash
    gunicorn app:app
    ```

    Rode o comando na pasta do projeto: o Gunicorn carrega dali o `gunicorn.conf.py`, que define o endereço (`0.0.0.0`) e a porta (`PORT`, ou `5000` se ela não estiver definida). Ajustes do Gunicorn, como o número de workers, podem ser passados pela variável `GUNICORN_CMD_ARGS` (exemplo: `GUNICORN_CMD_ARGS="--workers 3"`).

4.  **Verifique o acesso:**
    A aplicação estará rodando. Agora você pode acessá-la usando o IP Público ou o DNS Público da sua instância EC2, seguido da porta definida em `PORT` (padrão `5000`).
    Exemplo: `http://54.207.111.222:5000/health`

    Para confirmar que a aplicação também alcança o RDS e a tabela existe, acesse `/ready` (exemplo: `http://54.207.111.222:5000/ready`). A resposta deve ser `{"status": "ready"}`. Se vier `503` com `{"status": "unavailable"}`, o motivo aparece no log do Gunicorn. Em um health check de balanceador de carga, use o `/ready`: ele tira a instância do ar quando ela não consegue atender requisições.

> **Nota:** O comando `gunicorn` acima executa a aplicação no *foreground*. Se você fechar sua sessão SSH, a aplicação irá parar. Em um ambiente de produção real, usaríamos um gerenciador de processos como `systemd` para rodar a aplicação como um serviço, mas para este desafio, rodar no foreground é suficiente.

---

## 딜 Entregáveis da Fase 1

Você deve entregar os seguintes itens:

1.  **Vídeo de Demonstração (até 15 minutos):**
    - Apresentação rápida da aplicação rodando localmente com Docker.
    - Explicação do seu diagrama de arquitetura para a AWS.
    - Demonstração da aplicação rodando na EC2, provando que está conectada ao RDS.
    - Mostre as configurações de Security Group que garantem a segurança do ambiente.

2.  **Documentação:**
    - Link para o seu diagrama de arquitetura ([Miro](https://miro.com/), [Diagrams.net](https://app.diagrams.net/), etc.).

3.  **Relatório de Entrega (`ENTREGA.md` ou `.pdf`):**
    - Nomes dos participantes.
    - Link para o vídeo e para a documentação.
    - Resumo dos desafios encontrados e das decisões tomadas.

## 💡 Dicas e Pontos de Atenção

- **⚠️ SEGURANÇA:** Nunca, jamais, suba suas chaves de acesso da AWS para o seu repositório Git.
- **💸 CUSTOS:** Fique atento aos recursos que você cria na AWS. Utilize o *AWS Academy* ou *Free Tier* sempre que possível e **lembre-se de desligar ou remover os recursos** após a avaliação do desafio.
- **📝 DOCUMENTAÇÃO:** Uma boa documentação é parte crucial da cultura DevOps. Descreva suas escolhas e justifique-as.

Boa sorte!