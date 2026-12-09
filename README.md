# API de Cadastro de Tarefas com Docker Compose

Aplicação backend para gerenciamento de tarefas (CRUD) desenvolvida em **Python (FastAPI)** integrada a um banco de dados **PostgreSQL**, com ambiente totalmente conteinerizado e orquestrado via **Docker Compose**.

## Arquitetura do Projeto

O ambiente é composto por dois containers isolados que se comunicam através de uma rede privada gerenciada pelo Docker:

* **Serviço `api` (`api_tarefas`):** Aplicação FastAPI servida pelo Uvicorn na porta `8000` (exposta para o host). Comunica-se com o banco utilizando o ORM SQLAlchemy e o driver `psycopg2`.
* **Serviço `db` (`postgres_tarefas`):** Banco de dados PostgreSQL 16 Alpine acessível apenas internamente pela rede do Docker, protegido por `healthcheck` para garantir que a API inicie somente após o banco estar pronto.
* **Rede (`app_network`):** Rede do tipo `bridge` que fornece resolução DNS interna, permitindo que a API encontre o banco pelo hostname `db`.
* **Volume (`postgres_data`):** Volume persistente mapeado para `/var/lib/postgresql/data`, garantindo que os registros permaneçam salvos mesmo após a remoção dos containers.

## Tecnologias Utilizadas

* **Python 3.12** & **FastAPI 0.115.6**
* **Uvicorn 0.34.0**
* **SQLAlchemy 2.0.36** & **Psycopg2-binary 2.9.10**
* **PostgreSQL 16 (Alpine)**
* **Docker** & **Docker Compose**

## Estrutura de Pastas

```text
projeto-tarefas/
├── app/
│   └── main.py            # Código da API, modelos ORM e rotas CRUD
├── requirements.txt       # Dependências Python com versões fixadas
├── Dockerfile             # Instruções de build da imagem da API
├── docker-compose.yml     # Orquestração dos serviços, rede e volume
└── README.md              # Documentação do projeto
```

## Pré-requisitos

* [Docker](https://docs.docker.com/get-docker/) e [Docker Compose](https://docs.docker.com/compose/) instalados na máquina.

## Como Executar

1. Clone ou acesse a pasta raiz do projeto:
   ```bash
   cd projeto-tarefas
   ```

2. Construa a imagem da API e inicie os containers em segundo plano:
   ```bash
   docker compose up --build -d
   ```

3. Acesse a documentação interativa (Swagger UI) no navegador:
   ```text
   http://localhost:8000/docs
   ```

## Endpoints da API

| Método | Rota | Descrição |
| :--- | :--- | :--- |
| `POST` | `/tarefas` | Cadastra uma nova tarefa |
| `GET` | `/tarefas` | Lista todas as tarefas cadastradas |
| `PUT` | `/tarefas/{id}` | Atualiza o título e/ou status de uma tarefa |
| `DELETE` | `/tarefas/{id}` | Remove uma tarefa pelo ID |

### Exemplos de Requisições (`curl`)

* **Cadastrar tarefa (`POST`):**
  ```bash
  curl -X POST http://localhost:8000/tarefas \
    -H "Content-Type: application/json" \
    -d '{"titulo": "Estudar Docker Compose", "concluida": false}'
  ```

* **Listar tarefas (`GET`):**
  ```bash
  curl http://localhost:8000/tarefas
  ```

* **Atualizar tarefa (`PUT`):**
  ```bash
  curl -X PUT http://localhost:8000/tarefas/1 \
    -H "Content-Type: application/json" \
    -d '{"concluida": true}'
  ```

* **Excluir tarefa (`DELETE`):**
  ```bash
  curl -X DELETE http://localhost:8000/tarefas/1
  ```

## Comandos Úteis de Gerenciamento e Teste

* **Acompanhar logs em tempo real:**
  ```bash
  docker compose logs -f
  ```

* **Inspecionar a rede e o volume:**
  ```bash
  docker network inspect projeto-tarefas_app_network
  docker volume inspect projeto-tarefas_postgres_data
  ```

* **Testar persistência dos dados (derrubar e subir novamente):**
  ```bash
  docker compose down
  docker compose up -d
  curl http://localhost:8000/tarefas
  ```

* **Encerrar containers e apagar também o volume de dados:**
  ```bash
  docker compose down -v
  ```