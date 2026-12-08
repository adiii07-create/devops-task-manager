# DevOps Task Manager API

A working FastAPI task-management application that is used as an end-to-end DevOps learning project. It covers the original project scope: backend API, source control, automated tests, Docker, GitHub Actions, Amazon ECR, EC2, Terraform, Jenkins, and Prometheus/Grafana monitoring.

> EC2 is the first deployment target. Kubernetes/EKS is an advanced extension, not part of the initial implementation, to avoid unnecessary complexity and AWS cost.

## Features

- Create, list, retrieve, update and delete tasks.
- Health check at `/health`.
- Prometheus metrics at `/metrics`.
- SQLite persistence; data survives application/container restarts while the named Docker volume is retained.

## Tools and purpose

| Tool | Purpose |
|---|---|
| Python + FastAPI | Backend application |
| Git + GitHub | Source control |
| Pytest | Automated testing |
| Ruff | Python linting |
| Docker | Containerization |
| Docker Compose | Local multi-container orchestration |
| GitHub Actions | CI/CD |
| Amazon ECR | Docker image registry |
| Amazon EC2 | Application hosting |
| Terraform | Infrastructure as Code |
| Jenkins | Alternative CI/CD pipeline practice |
| Prometheus + Grafana | Monitoring |

## Project structure

```text
devops-task-manager/
├── app/                         # FastAPI application and SQLite layer
├── tests/                       # Pytest suite
├── .github/workflows/           # CI/CD and Terraform validation
├── monitoring/                  # Prometheus and Grafana configuration
├── terraform/                   # AWS infrastructure as code
├── scripts/                     # EC2 deployment helper
├── docs/                        # Architecture and AWS deployment guide
├── Dockerfile
├── docker-compose.yml
├── Jenkinsfile
├── requirements.txt
└── requirements-dev.txt
```

## Run locally

Python 3.12+ is recommended.

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Git Bash:

```bash
python -m venv venv
source venv/Scripts/activate
```

Install dependencies and run:

```bash
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Open:
- API: http://127.0.0.1:8000/
- Swagger: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health
- Metrics: http://127.0.0.1:8000/metrics

By default, local SQLite data is stored at `./data/tasks.db`. Set `DATABASE_PATH` to change it.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Health check |
| POST | `/tasks` | Create a task |
| GET | `/tasks` | List all tasks |
| GET | `/tasks/{task_id}` | Retrieve one task |
| PUT | `/tasks/{task_id}` | Update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |
| GET | `/metrics` | Prometheus metrics |

Example POST body:

```json
{
  "title": "Learn Docker",
  "description": "Containerize the FastAPI application",
  "completed": false
}
```

A successful create returns HTTP `201 Created`.

## Tests and lint

```bash
pytest -v
pytest -v --cov=app --cov-report=term-missing
ruff check app tests
```

## Docker

```bash
docker build -t devops-task-manager:v1 .
docker run -d --name task-manager -p 8000:8000 -v task-manager-data:/data devops-task-manager:v1
docker ps
docker logs task-manager
```

The image runs as a non-root user and includes a Docker health check.

## Docker Compose

```bash
docker compose up -d --build
docker compose ps
docker compose logs -f api
```

Stop services without deleting stored data:

```bash
docker compose down
```

Delete containers and all named data volumes (destructive):

```bash
docker compose down -v
```

## Prometheus and Grafana

Copy `.env.example` to `.env` and set a strong `GRAFANA_ADMIN_PASSWORD`. Start the monitoring profile:

```bash
docker compose --profile monitoring up -d --build
```

- Prometheus: http://127.0.0.1:9090
- Grafana: http://127.0.0.1:3000
- Grafana username: `admin`
- Grafana password: `.env` value

The provisioned Grafana dashboard charts HTTP request rate and p95 latency. Generate API traffic through Swagger to see metrics.

## GitHub Actions

On pull requests and pushes to `main`, CI:
1. Installs development dependencies.
2. Runs Ruff.
3. Runs Pytest with coverage.
4. Builds the Docker image.

Publishing to ECR and deploying to EC2 are opt-in. Configure AWS OIDC first, then set repository secret `AWS_ROLE_TO_ASSUME` and variables `AWS_REGION`, `ECR_REPOSITORY`, `ENABLE_AWS_DEPLOYMENT`, `EC2_INSTANCE_ID`, and `ENABLE_EC2_DEPLOY`. See [docs/aws-deployment.md](docs/aws-deployment.md).

## Terraform

Terraform provisions ECR, EC2, IAM roles, a security group and GitHub OIDC trust. Since an ECR repository was already created manually during project practice, import it into Terraform state before applying:

```bash
cd terraform
terraform init
terraform import aws_ecr_repository.app devops-task-manager
terraform plan
```

See [docs/aws-deployment.md](docs/aws-deployment.md) for OIDC provider import, GitHub settings and deployment instructions. Never commit Terraform state or credentials.

## Jenkins

`Jenkinsfile` is an alternative pipeline for Jenkins practice: checkout, install/test/lint, Docker build and (on `main`) ECR push. The Jenkins agent needs Python, Docker, AWS CLI and ECR permissions. Configure credential IDs `aws-access-key-id` and `aws-secret-access-key`; for production prefer an IAM role or short-lived credentials.

## Cost and security notes

- Check current EC2, ECR storage, public IPv4 and data-transfer pricing.
- Stop or destroy cloud resources when not in use.
- Do not commit AWS credentials, `.env`, SSH private keys, Terraform state or plans.
- Prefer IAM roles and GitHub OIDC to long-lived access keys.
- The API has no authentication; do not store sensitive personal data.
- SQLite is suitable for this single-instance learning project. Use a managed database for multi-instance production.
- Restrict port 8000 and add HTTPS before production use.

## Project checklist

- [x] FastAPI CRUD and health check
- [x] SQLite persistence
- [x] Pytest suite and Ruff linting
- [x] Dockerfile and Docker Compose
- [x] GitHub Actions CI and Docker build
- [x] ECR publishing workflow
- [x] EC2 deployment workflow through SSM
- [x] Terraform definitions for AWS resources
- [x] Jenkins pipeline
- [x] Prometheus/Grafana monitoring configuration
- [ ] Apply infrastructure and verify AWS resources in the account
- [ ] Configure GitHub OIDC settings and run cloud deployment
- [ ] Verify the live EC2 API endpoint

See [docs/architecture.md](docs/architecture.md) for the architecture diagram.
