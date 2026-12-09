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
    Abra um novo terminal e execute o seguinte comando `curl` (se você mudou `HOST_PORT` no `.env`, troque `5000` pela porta escolhida):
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

Crie o RDS com **PostgreSQL 18**, a mesma versão major do banco local do Compose (`postgres:18`).

A EC2 não constrói nada. A pipeline do GitHub Actions gera a imagem a cada push na `main` e a publica no GitHub Container Registry (GHCR). A EC2 só baixa essa imagem e a executa com a configuração do ambiente. Não é preciso clonar o repositório nem instalar Python ou dependências na instância.

> **Importante:** Lembre-se de configurar o **Security Group** da sua instância EC2 para permitir tráfego de entrada na porta da aplicação (`5000`, ou a que você definir em `HOST_PORT`) e na porta `22` (para o SSH). O Security Group do RDS deve permitir tráfego na porta do banco (`5432`, ou a que estiver na `DATABASE_URL`) vindo do Security Group da sua EC2. A EC2 também precisa de saída para a internet na porta `443`, para baixar a imagem do GHCR (a regra de saída padrão do Security Group já permite).

> **Arquitetura da instância:** a imagem é publicada só para `linux/amd64`. Use uma instância x86_64 (ex.: `t3.micro`), não uma Graviton/ARM (`t4g`, `m7g`...).

### Versões disponíveis

Cada push na `main` publica a imagem com a tag `sha-<commit>`. Quando os commits geram uma release (Conventional Commits: `feat` ou `fix`), a mesma imagem recebe também a tag `vX.Y.Z`. As versões aparecem nas [Releases](https://github.com/MateusFelipe12/toggle-master-monolith/releases) do repositório e no [pacote do GHCR](https://github.com/MateusFelipe12/toggle-master-monolith/pkgs/container/toggle-master-monolith). Em produção, use sempre uma tag `vX.Y.Z`.

O pacote é público: a imagem não carrega nenhum segredo (a configuração vem do ambiente) e a EC2 baixa sem `docker login`.

### 1. Instale o Docker

Escolha a opção correspondente ao sistema operacional da sua instância EC2.

**Opção A: Amazon Linux 2023**

```bash
sudo dnf install -y docker
sudo systemctl enable --now docker    # liga o Docker e o configura para subir no boot
sudo usermod -aG docker $USER
# O Amazon Linux não traz o plugin do Compose: instale a partir da release oficial.
sudo mkdir -p /usr/local/lib/docker/cli-plugins
sudo curl -fsSL "https://github.com/docker/compose/releases/latest/download/docker-compose-linux-$(uname -m)" \
  -o /usr/local/lib/docker/cli-plugins/docker-compose
sudo chmod +x /usr/local/lib/docker/cli-plugins/docker-compose
```

**Opção B: Ubuntu Server 22.04 / 24.04 LTS**

```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh    # instala o Docker Engine e o plugin do Compose
sudo usermod -aG docker $USER
```

Nas duas opções, saia da sessão SSH e entre de novo, para o grupo `docker` passar a valer, e confira a instalação:

```bash
docker compose version
```

### 2. Prepare a pasta do deploy

```bash
mkdir -p ~/togglemaster && cd ~/togglemaster
curl -fsSL https://raw.githubusercontent.com/MateusFelipe12/toggle-master-monolith/main/docker-compose.prod.yaml -o compose.yaml
```

O `docker-compose.prod.yaml` só descreve como rodar a imagem: serviços, porta e variáveis. O código está dentro da imagem. Salvo como `compose.yaml`, o `docker compose` encontra o arquivo sozinho nesta pasta, sem precisar de `-f`.

### 3. Configure as variáveis de ambiente

Crie o arquivo `.env` na mesma pasta (com `nano .env` ou `vi .env`), com os dados do seu RDS e a versão que vai rodar:

```bash
IMAGE_TAG=v1.0.0
DATABASE_URL=postgresql://usuario:senha@endpoint-do-rds:5432/banco
HOST_PORT=5000
```

Depois, restrinja o acesso ao arquivo:

```bash
chmod 600 .env    # só o seu usuário consegue ler o arquivo
```

| Variável | Obrigatória | Valor na EC2 |
| :-- | :-- | :-- |
| `IMAGE_TAG` | sim | Versão da imagem, ex.: `v1.0.0` |
| `DATABASE_URL` | sim | `postgresql://usuario:senha@endpoint-do-rds:5432/banco` |
| `HOST_PORT` | não (padrão `5000`) | Porta publicada na EC2. Dentro do container a aplicação sempre escuta na `5000` |
| `DB_WAIT_TIMEOUT` | não (padrão `60`) | Segundos que o container espera o RDS aceitar conexões antes de desistir |
| `GUNICORN_CMD_ARGS` | não | Parâmetros extras do Gunicorn, ex.: `--workers 3`. Para aplicar, rode `docker compose up -d` de novo |

O Compose lê o `.env` da pasta e repassa ao container só as variáveis listadas no `compose.yaml`. Caracteres especiais na senha precisam ser codificados na URL (`@` vira `%40`).

> **⚠️ AVISO DE SEGURANÇA:** O `.env` fica só no disco da EC2. **NUNCA** salve suas senhas e endpoints diretamente no código ou em arquivos versionados no Git!

Se faltar `IMAGE_TAG` ou `DATABASE_URL`, o `docker compose` se recusa a subir e diz qual variável falta. Se a `DATABASE_URL` estiver incompleta ou uma porta tiver valor inválido, o container encerra com uma mensagem `Erro de configuração: ...` que diz qual variável corrigir.

### 4. Suba a aplicação

```bash
docker compose pull     # baixa a imagem da versão definida em IMAGE_TAG
docker compose up -d
```

O Compose sobe dois serviços, nesta ordem:

| Serviço | O que faz | Quando sobe |
| :-- | :-- | :-- |
| `migrate` | cria a tabela `flags` no RDS (`flask init-db`) e termina | primeiro |
| `app` | a API (Gunicorn) | só depois que o `migrate` termina com sucesso |

A migração pode rodar quantas vezes for preciso: ela só cria a tabela se ela não existir. O `-d` roda tudo em segundo plano, então a aplicação continua de pé depois que você fecha a sessão SSH. O `restart: unless-stopped` do `app` sobe o container de novo se o processo cair ou se a EC2 reiniciar.

Para conferir:

```bash
docker compose ps -a            # migrate: exited (0); app: running
docker compose logs migrate     # última linha: Tabela 'flags' inicializada com sucesso.
docker compose logs -f app      # log da API (Ctrl + C sai do log, a aplicação continua rodando)
```

Se a migração falhar, a aplicação não sobe e o Compose mostra `service "migrate" didn't complete successfully`. O motivo aparece em `docker compose logs migrate`. Corrija o problema (em geral a `DATABASE_URL` ou o Security Group do RDS) e rode `docker compose up -d` de novo.

### 5. Verifique o acesso

Acesse a aplicação pelo IP Público ou pelo DNS Público da sua instância EC2, seguido da porta definida em `HOST_PORT` (padrão `5000`).
Exemplo: `http://54.207.111.222:5000/health`

A resposta traz a versão da imagem que está rodando, que é o commit de onde ela foi construída (o mesmo da tag `sha-<commit>`):

```json
{
  "status": "ok",
  "version": "c002577"
}
```

Para confirmar que a aplicação também alcança o RDS e a tabela existe, acesse `/ready` (exemplo: `http://54.207.111.222:5000/ready`). A resposta deve ser `{"status": "ready"}`. Se vier `503` com `{"status": "unavailable"}`, o motivo aparece em `docker compose logs app`. Em um health check de balanceador de carga, use o `/ready`: ele tira a instância do ar quando ela não consegue atender requisições.

### Atualizar ou voltar para uma versão anterior

1. Troque a `IMAGE_TAG` no `.env` pela versão desejada: uma nova (ex.: `v1.1.0`) ou a anterior, para fazer rollback.
2. Baixe a imagem e recrie os containers:

    ```bash
    docker compose pull
    docker compose up -d
    ```

O Compose roda o `migrate` de novo e troca o container do `app` pelo da nova imagem. Nada é construído na EC2: voltar uma versão é apontar para uma imagem que já existe no registry. O rollback troca o código, mas não desfaz mudanças feitas no banco.

### Parar a aplicação

```bash
docker compose down
```

Remove os containers. Os dados ficam no RDS e não são afetados. Depois de um `down`, a aplicação só volta com um novo `docker compose up -d`.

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