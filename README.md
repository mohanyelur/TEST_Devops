# Employee Management – DevOps Project

The complete application source is in the **[employee-management](./employee-management/)** folder.

## Technology stack
- React + Vite frontend
- Flask REST API backend
- PostgreSQL database
- Docker and Docker Compose
- Jenkins CI/CD pipeline
- Trivy container image scanning
- Kubernetes manifests for deployment
- Prometheus metrics and Grafana dashboard

## Quick start
Follow the [project README](./employee-management/README.md). From the repository root:

```bash
cd employee-management
cp .env.example .env
docker compose up --build -d
```

Frontend: http://localhost:8080  
API health: http://localhost:5000/health

## Note
The Kubernetes PostgreSQL StatefulSet is a learning/lab setup. For production, use managed PostgreSQL (such as Amazon RDS/Aurora), secure secret management, backups, TLS, restricted network access and least-privilege IAM/RBAC. Configure Jenkins registry and cluster credentials before enabling its Kubernetes deployment stage.
