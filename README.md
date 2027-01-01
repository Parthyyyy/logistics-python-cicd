# Shipment API with automated delivery

[![CI/CD](https://github.com/Parthyyyy/logistics-python-cicd/actions/workflows/ci.yml/badge.svg)](https://github.com/Parthyyyy/logistics-python-cicd/actions/workflows/ci.yml)

A small FastAPI service for tracking shipments. The point of the project is how it gets delivered: every push is tested, packed into a container and published, and broken code never gets that far.

```mermaid
flowchart LR
  A[Push to main] --> B[Lint and tests]
  B -->|pass| C[Build the image and start it]
  C -->|it answers| D[Publish to Docker Hub]
  D --> E[Kubernetes runs it]
  B -->|fail| X[Stop]
  C -->|fail| X
```

A pull request runs the first two steps and publishes nothing.

## Try it

With Docker:

```
docker build -t logistics-app .
docker run -p 8000:8000 logistics-app
```

Or with Python 3.12:

```
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs to use the API in the browser.

| Request | What it does |
|---|---|
| `POST /shipments/` | Add a shipment |
| `GET /shipments/` | List all shipments |
| `GET /shipments/{id}` | Look one up |
| `PATCH /shipments/{id}` | Change its status |
| `GET /health` | Used by Kubernetes to check the container |

## Run it on Kubernetes

```
kubectl apply -f k8s/
kubectl get pods,services
```

Kubernetes restarts the container if `/health` stops answering. The container runs without root rights. I ran this on k3s on an AWS EC2 server.

To publish from your own fork, set `DOCKER_USERNAME` and `DOCKER_PASSWORD` in the repository's secrets and change the image name in `k8s/deployment.yaml`.

## Check a change

```
ruff check .
pytest
```

## Limits

Shipments are kept in memory, so a restart clears them, and the deployment runs a single copy because several copies would each have a different list. A shared database such as PostgreSQL is the next step.

## Background

Made during the Datagami skill course at Medi-Caps University, 2026.
