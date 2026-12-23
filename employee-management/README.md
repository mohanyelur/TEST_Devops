# Employee Management – full-stack DevOps learning project

**Stack:** React + Vite frontend, Flask REST API, PostgreSQL, Docker Compose, Jenkins, Trivy, Kubernetes, Prometheus and Grafana.

## Local run
Requires Docker Engine and Docker Compose v2.
```bash
cp .env.example .env
docker compose up --build -d
docker compose ps
```
Open http://localhost:8080. API health: http://localhost:5000/health. Metrics: http://localhost:5000/metrics.
Stop with `docker compose down`; remove the local database volume too with `docker compose down -v`.

## API endpoints
- GET /api/employees – list
- POST /api/employees – create JSON fields name, email, department, role
- GET /api/employees/<id> – retrieve
- PUT /api/employees/<id> – update
- DELETE /api/employees/<id> – delete
- GET /health, /ready and /metrics

## Backend tests
```bash
cd backend
python -m venv .venv
# Activate the virtual environment, then:
pip install -r requirements.txt
DATABASE_URL=sqlite:///test.db pytest -q
```

## Kubernetes / EKS
1. Build and push API/UI images, replacing YOUR_REGISTRY with your Docker registry namespace:
```bash
docker build -t YOUR_REGISTRY/employee-api:1.0.0 ./backend
docker build -t YOUR_REGISTRY/employee-ui:1.0.0 ./frontend
docker push YOUR_REGISTRY/employee-api:1.0.0
docker push YOUR_REGISTRY/employee-ui:1.0.0
```
2. Change image names in k8s/backend.yaml and k8s/frontend.yaml.
3. Create namespace and secret (never commit the real password):
```bash
kubectl apply -f k8s/namespace.yaml
kubectl -n employee create secret generic employee-db --from-literal=POSTGRES_PASSWORD='USE_A_STRONG_PASSWORD'
```
4. Apply manifests:
```bash
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/backend.yaml
kubectl apply -f k8s/frontend.yaml
kubectl -n employee get pods,svc
```
5. Install an Ingress controller, configure k8s/ingress.yaml with your DNS host and apply it.

The in-cluster PostgreSQL StatefulSet is for labs only. Production should use managed PostgreSQL such as Amazon RDS/Aurora, private networking, encryption, backups and managed secret rotation. The API creates tables at startup for this learning project; use Alembic/Flask-Migrate migrations in production.

## Jenkins pipeline
The Jenkins agent requires Docker, Python 3, kubectl and Trivy. Configure the Jenkins job's Pipeline script path as `employee-management/Jenkinsfile`. Before enabling DEPLOY_TO_K8S, create the namespace-scoped `employee-db` Secret described above in the target cluster. Add:
- registry-credentials: registry username/password
- kubeconfig-file: secret file with least-privilege cluster access

Configure REGISTRY, IMAGE_PREFIX and K8S_NAMESPACE. Keep DEPLOY_TO_K8S=false until the registry and Kubernetes credentials are configured. Trivy blocks HIGH/CRITICAL image findings.

## Prometheus and Grafana
The backend exposes http_requests_total and http_request_duration_seconds at /metrics. Pod annotations advertise scrape settings. Configure Prometheus pod discovery or a ServiceMonitor/PodMonitor. monitoring/prometheus.yml is a standalone reference. Import monitoring/grafana-dashboard.json into Grafana and select a Prometheus data source.

## Security
Do not commit .env, passwords, registry tokens, cloud keys or kubeconfig. Use Jenkins Credentials, Kubernetes Secrets/external secret management, least-privilege RBAC/IAM and TLS/authentication at ingress. This is a learning baseline, not production-certified.
