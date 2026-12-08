# Kubernetes deployment

These manifests target a Kubernetes cluster with a default dynamic StorageClass for the SQLite PVC. Replace the image placeholder in `api.yaml` with your ECR repository URI and an immutable image tag.

## 1. Configure ECR image pulls

For EKS, attach ECR read permissions to the worker-node IAM role (for example, the AWS managed `AmazonEC2ContainerRegistryReadOnly` policy). For self-managed EC2 Kubernetes nodes, attach an equivalent least-privilege ECR pull policy to the node instance profile. Avoid committing Docker registry credentials to Git.

## 2. Create namespace and Grafana secret

```bash
kubectl apply -f namespace.yaml
kubectl -n task-manager create secret generic grafana-admin --from-literal=password='REPLACE_WITH_A_LONG_RANDOM_PASSWORD'
```

## 3. Deploy the API and monitoring

```bash
kubectl apply -f api.yaml
kubectl apply -f monitoring.yaml
kubectl -n task-manager get pods,svc,pvc
```

Port-forward services for local access (run each command in a separate terminal):

```bash
kubectl -n task-manager port-forward svc/task-manager-api 8000:8000
kubectl -n task-manager port-forward svc/prometheus 9090:9090
kubectl -n task-manager port-forward svc/grafana 3000:3000
```

Grafana login is `admin`; use the password supplied when creating the Kubernetes Secret.

## Limitations

- SQLite is configured with one API replica and one ReadWriteOnce PVC. Do not scale horizontally; migrate to PostgreSQL or a managed database first.
- Prometheus uses ephemeral storage. Add a PVC and retention settings for durable metrics.
- Grafana provisions the Prometheus data source. Import `monitoring/grafana/dashboards/task-manager.json` manually, or add dashboard provisioning.
- For production, add TLS ingress, NetworkPolicies, PodDisruptionBudgets, secret management and image scanning.
