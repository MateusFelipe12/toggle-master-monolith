# Arquitetura — ToggleMaster Fase 1

## Por que esta aplicação é um monolito

O MVP é um único processo Python. Rotas HTTP, validação, SQL e a criação da tabela `flags` estão em `app.py`. O `Dockerfile` gera uma imagem só, e o `entrypoint.sh` espera o Postgres e executa o comando padrão da imagem (`CMD`), que sobe o Gunicorn no mesmo container. A criação da tabela (`flask init-db`) não fica no entrypoint: roda uma vez antes da aplicação, como processo separado com a mesma imagem (serviço `migrate` no Compose).

Não há serviços separados para API, autenticação ou avaliação de flag. Um deploy publica a plataforma inteira.

Para um MVP isso é uma vantagem: um repositório, um processo e um banco. O time sobe a API rápido, depura em um lugar só e valida a ideia de feature flag antes de separar componentes.

O limite aparece quando o uso cresce. Escalar a API escala o processo inteiro. Uma falha no processo tira a API do ar. Cada mudança passa pelo mesmo artefato. Times diferentes não conseguem evoluir partes da plataforma com ciclos próprios. As fases seguintes do curso partem deste MVP para um sistema distribuído.

O código entregue cobre criar, listar, consultar e atualizar flags (`POST`, `GET` e `PUT` em `/flags`). Não há rota `DELETE`.

## Desenho na AWS

A EC2 fica na sub-rede pública e recebe o tráfego da API na porta 5000. O RDS PostgreSQL fica em sub-rede privada, sem IP público. A EC2 abre a conexão com o banco. O banco não inicia conexão de volta.

A AWS exige subnet group com sub-redes em pelo menos duas zonas de disponibilidade, mesmo com RDS single-AZ. O desenho reserva duas sub-redes privadas. Só uma recebe a instância.

```mermaid
flowchart LR
  user[Cliente]
  igw[Internet Gateway]
  subgraph vpc [VPC]
    subgraph pub [Sub-rede pública]
      ec2[EC2 ToggleMaster :5000]
    end
    subgraph privA [Sub-rede privada AZ-a]
      rds[(RDS PostgreSQL :5432)]
    end
    subgraph privB [Sub-rede privada AZ-b]
      spare[Reservada ao subnet group]
    end
  end
  ghcr[GHCR: imagem publicada pela pipeline]
  user -->|HTTP 5000| igw --> ec2
  ec2 -->|5432 apenas do SG da EC2| rds
  ec2 -->|docker pull, HTTPS 443| igw -.-> ghcr
```

Arquivo editável: [diagrama/toggle-master-fase1.drawio](diagrama/toggle-master-fase1.drawio).

## Security groups

| Grupo | Inbound | Quem fala com quem |
|---|---|---|
| `sg-ec2` | 22 só do IP de administração; 5000 da internet para a API | Cliente entra na EC2. SSH fica restrito. A saída padrão (liberada) permite à EC2 baixar a imagem do GHCR na 443 |
| `sg-rds` | 5432 com origem `sg-ec2` | Só a EC2 alcança o Postgres |

O enunciado também cita 80 e 443. Dentro do container, o Gunicorn escuta na 5000 (`gunicorn app:app`, com endereço e porta lidos do `gunicorn.conf.py`), e o Compose publica essa porta na EC2 na porta definida em `HOST_PORT`, com padrão 5000. A porta aberta para o teste público é a 5000. 80 e 443 entram no desenho se um proxy passar a terminar HTTP na frente do Gunicorn.

A conexão com o RDS entra como uma única string de conexão (`DATABASE_URL`), guardada no `.env` da EC2 (com `chmod 600`). O Compose lê esse arquivo e injeta o valor no container como variável de ambiente. Esse valor fica fora do código e do Git, e a aplicação não sobe se ele faltar ou estiver incompleto. No Compose local a mesma variável vem do `.env` e aponta para o serviço `db`.

## Decisões

- PostgreSQL 18 no RDS, a mesma versão major da imagem `postgres:18` do Compose. A 13 já saiu do suporte padrão do RDS.
- Instância pequena (`t3.micro` ou equivalente do Free Tier / AWS Academy) e RDS single-AZ, porque o objetivo da fase é validar o caminho de deploy.
- Aplicação rodando na EC2 em container, com `docker compose` e o `docker-compose.prod.yaml`, como no guia do repositório. A EC2 não constrói nada: baixa a imagem que a pipeline publicou no GHCR. O container fica em segundo plano com `restart: unless-stopped`, então a sessão SSH não precisa ficar aberta.
- Imagem no GitHub Container Registry (GHCR): fica junto do repositório e a pipeline publica com o `GITHUB_TOKEN`, sem credencial extra. O ECR foi descartado porque as credenciais do AWS Academy expiram e a pipeline perderia o acesso.
- Versão gerada pela pipeline com semver (semantic-release e Conventional Commits). Toda imagem recebe a tag `sha-<commit>`, e as releases recebem também `vX.Y.Z`. A EC2 roda sempre uma `vX.Y.Z`, definida na `IMAGE_TAG`.
- Pacote público no GHCR. A imagem não carrega segredo (a config vem do ambiente) e o código já é público, então a EC2 baixa sem `docker login` e sem token guardado na instância.
- Instância x86_64, porque a imagem é publicada só para `linux/amd64`.
- Região única, definida na hora do provisionamento e repetida na calculadora de preços. O print da estimativa mensal vai no relatório de entrega.
