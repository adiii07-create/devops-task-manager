# DevOps Task Manager

An end-to-end DevOps learning project: FastAPI, SQLite, Docker, GitHub Actions, Terraform, AWS EC2/ECR, Kubernetes, Prometheus and Grafana.

See [architecture](docs/architecture.md) and the [AWS deployment guide](docs/aws-deployment.md).

## Features

- REST API to create, list, retrieve, update and delete tasks.
- SQLite persistence across application restarts.
- Health/readiness endpoints: `/health`, `/ready`.
- Prometheus metrics at `/metrics`.
- Automated linting, tests and container build in GitHub Actions.
- Optional AWS image publishing and EC2 deployment through GitHub OIDC and SSM.
- Terraform infrastructure definitions and Kubernetes manifests.
- Prometheus and Grafana local monitoring stack with a provisioned dashboard.

## Technology stack

| Technology | Role |
|---|---|
| Python + FastAPI | REST API |
| SQLite | Persistent database |
| Pytest + Ruff | Testing and linting |
| Docker + Compose | Containerization |
| GitHub Actions | Primary CI/CD |
| AWS ECR + EC2 + IAM + SSM | Cloud deployment |
| Terraform | Infrastructure as Code |
| Kubernetes | Container orchestration |
| Prometheus + Grafana | Metrics and dashboards |
| Jenkins | Optional alternative CI pipeline |

## Run locally

Python 3.12+:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

On Windows PowerShell, activate with `.venv\\Scripts\\Activate.ps1`. Open `http://127.0.0.1:8000/docs`. Default database: `data/tasks.db`; override with `DATABASE_PATH`.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Welcome |
| GET | `/health` | Health/database check |
| GET | `/ready` | Readiness |
| POST | `/tasks` | Create task (201) |
| GET | `/tasks` | List tasks |
| GET | `/tasks/{id}` | Get task |
| PUT | `/tasks/{id}` | Update task |
| DELETE | `/tasks/{id}` | Delete task (204) |
| GET | `/metrics` | Prometheus metrics |

Example:

```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H 'Content-Type: application/json' \
  -d '{"title":"Learn Terraform","description":"Provision AWS with IaC","completed":false}'
```

## Tests

```bash
ruff check app tests
pytest -v --cov=app --cov-report=term-missing
```

## Docker

```bash
docker build -t devops-task-manager:local .
docker run -d --name task-manager -p 8000:8000 \
  -v task-manager-data:/data \
  -e DATABASE_PATH=/data/tasks.db devops-task-manager:local
```

## Docker Compose + monitoring

Copy `.env.example` to `.env` and set a strong Grafana password:

```bash
docker compose --profile monitoring up -d --build
```

- API: http://127.0.0.1:8000
- Prometheus: http://127.0.0.1:9090
- Grafana: http://127.0.0.1:3000 (username `admin`)

Generate API requests through Swagger to populate metrics. Stop services with `docker compose down`. `docker compose down -v` deletes named data volumes.

## AWS + Terraform

The default AWS region is Sydney (`ap-southeast-2`). The Terraform configuration is set up to reference the existing `t3.micro` EC2 instance `i-059a9940de286cc42`; it does not create or replace an EC2 instance. The stopped instance `i-077fc696b4c455adc` is not used.

Follow [docs/aws-deployment.md](docs/aws-deployment.md). The cloud workflow is opt-in and uses GitHub OIDC, ECR and SSM. Confirm the instance's current IAM profile and SSM status before deployment, and review the Terraform plan and AWS costs before applying.

## Kubernetes

See [k8s/README.md](k8s/README.md). Manifests use one API replica and a persistent volume because SQLite is not a multi-replica database. Replace the ECR image placeholder before applying.

## Jenkins (optional)

The Jenkinsfile is an alternative learning pipeline. It requires a Jenkins agent with Python, Docker, AWS CLI and suitable IAM permissions. GitHub Actions is the primary CI/CD path.

## Limitations and production hardening

- The API has no authentication; do not store sensitive data.
- SQLite is for a single-instance demo. Use PostgreSQL/RDS before horizontal scaling.
- Add HTTPS, authentication, secrets management and private networking before production.
- Terraform apply and AWS deployment require your own AWS account and explicit approval.
