# Architecture

```mermaid
flowchart TD
  Dev[Developer] --> Git[GitHub repository]
  Git --> CI[GitHub Actions: lint and tests]
  CI --> Build[Docker image build]
  Build --> ECR[Amazon ECR]
  CI --> OIDC[GitHub OIDC role]
  OIDC --> SSM[AWS Systems Manager]
  SSM --> EC2[Amazon EC2 Docker host]
  ECR --> EC2
  EC2 --> API[FastAPI task manager]
  API --> DB[(SQLite volume)]
  API --> Prom[Prometheus]
  Prom --> Graf[Grafana dashboards]
  ECR --> K8s[Kubernetes deployment]
  K8s --> APIK[API pod + persistent volume]
  APIK --> PromK[Prometheus]
  PromK --> GrafK[Grafana]
```

## Request flow

1. Developers push code or open a pull request.
2. GitHub Actions installs dependencies, runs Ruff and pytest, and builds the container.
3. When AWS deployment is enabled on the protected `main` branch, GitHub exchanges its OIDC token for a short-lived AWS role session.
4. The workflow pushes a tagged image to ECR and uses Systems Manager Run Command to deploy it to EC2.
5. The API exposes `/health`, `/ready` and `/metrics`; Prometheus scrapes metrics and Grafana visualizes request rate and latency.

## Design choices

- SQLite keeps the demo inexpensive and easy to run, but requires a single API replica and durable attached storage.
- The initial cloud target is a Docker host on EC2. Kubernetes manifests are a separate orchestration exercise.
- For production or multiple replicas, replace SQLite with RDS PostgreSQL, use TLS, private subnets, a load balancer, secret management and least-privilege IAM.
