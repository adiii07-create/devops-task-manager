# Kubernetes deployment

These manifests target a Kubernetes cluster with a default dynamic StorageClass (for the SQLite PVC) and nodes that can pull from the private ECR repository.

## 1. Authenticate and build/push the image

Configure AWS credentials for the cluster/node image-pull identity. Replace the placeholder registry in `api.yaml` with the ECR repository URI and use an immutable image tag.

```bash
aws ecr get-login-password --region ap-south-1 | kubectl create secret generic ecr-registry --namespace task-manager --from-file=.dockerconfigjson=/dev/stdin --type=kubernetes.io/dockerconfigjson
```

For real deployments, prefer the cloud's workload/node IAM integration for ECR pulls rather than a manually rotated registry secret. The example command above is illustrative; authenticate Docker with ECR and create the Kubernetes dockerconfigjson secret from Docker's config file if using this method.

## 2. Create the namespace and Grafana secret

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

Port-forward the UI/API for local access:

```bash
kubectl -n task-manager port-forward svc/task-manager-api 8000:8000
kubectl -n task-manager port-forward svc/prometheus 9090:9090
kubectl -n task-manager port-forward svc/grafana 3000:3000
```

Run each port-forward in a separate terminal. Grafana login is `admin` and the password is the Kubernetes Secret value.

## Important limitations

- SQLite is deliberately configured with one API replica and one ReadWriteOnce PVC. Do not scale this API horizontally with SQLite; use PostgreSQL or a managed database first.
- The Prometheus example uses ephemeral storage. Add a PVC and retention settings for durable monitoring.
- The Grafana example provisions the Prometheus data source. Import the dashboard from `monitoring/grafana/dashboards/task-manager.json` or add dashboard provisioning before use.
- For production, use TLS ingress, NetworkPolicies, PodDisruptionBudgets, resource sizing, secrets management and image scanning.
