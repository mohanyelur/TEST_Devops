# Employee Management – DevOps Project

The complete source bundle is available in **[employee-management-devops.zip](./employee-management-devops.zip)**.

## Stack
- React + Vite frontend
- Flask REST API backend
- PostgreSQL database
- Docker and Docker Compose
- Jenkins CI/CD pipeline
- Trivy container image scanning
- Kubernetes manifests for deployment
- Prometheus metrics and Grafana dashboard

## Quick start
Extract the ZIP and follow employee-management-devops/README.md.

```bash
unzip employee-management-devops.zip
cd employee-management-devops
cp .env.example .env
docker compose up --build -d
```

Open the frontend at http://localhost:8080. API health is available at http://localhost:5000/health.

## Important
The Kubernetes PostgreSQL StatefulSet is a learning/lab setup. For production, use a managed database such as Amazon RDS, secure secret management, backups, TLS, restricted network access, and least-privilege IAM/RBAC. Jenkins deployment is intentionally disabled by default until registry and cluster credentials are configured.