# Flask CI/CD Demo

![CI](https://github.com/san-2101/Academy-of-ai/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.13-blue)
![Flask](https://img.shields.io/badge/flask-3.1-lightgrey)
![Docker](https://img.shields.io/badge/docker-multi--stage-2496ED)

A small Flask REST API that shows a production-style DevOps workflow:

- A **multi-stage Dockerfile** for a small, secure image
- **Automated tests** with pytest
- A **GitHub Actions** pipeline that tests the code and builds the Docker image on every push to `main`
- **Health and readiness endpoints** for Docker `HEALTHCHECK` and Kubernetes probes

---

## Table of contents

- [Tech stack](#tech-stack)
- [Project structure](#project-structure)
- [API endpoints](#api-endpoints)
- [Getting started](#getting-started)
- [Running tests](#running-tests)
- [Running with Docker](#running-with-docker)
- [CI/CD pipeline](#cicd-pipeline)
- [Dockerfile explained](#dockerfile-explained)
- [Health checks and Kubernetes probes](#health-checks-and-kubernetes-probes)
- [Best practices used](#best-practices-used)
- [Troubleshooting](#troubleshooting)
- [Next steps](#next-steps)
- [Author](#author)

---

## Tech stack

| Layer | Tool |
|---|---|
| Language | Python 3.13 |
| Web framework | Flask 3.1 |
| Production server | Gunicorn |
| Testing | pytest |
| Containerization | Docker (multi-stage build) |
| CI/CD | GitHub Actions |

---

## Project structure

```
flask-cicd-demo/
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions pipeline
├── tests/
│   └── test_app.py             # pytest test cases
├── app.py                      # Flask application
├── requirements.txt            # Production dependencies
├── requirements-dev.txt        # Production + test dependencies
├── pytest.ini                  # pytest configuration
├── Dockerfile                  # Multi-stage Docker build
├── .dockerignore               # Files excluded from the Docker image
├── .gitignore                  # Files excluded from Git
└── README.md
```

---

## API endpoints

| Method | Route | Description | Example response |
|---|---|---|---|
| GET | `/` | Welcome message | `{"message": "Hello from Flask CI/CD demo!"}` |
| GET | `/health` | Liveness check | `{"status": "ok"}` |
| GET | `/ready` | Readiness check | `{"status": "ready"}` |
| GET | `/add/<a>/<b>` | Adds two integers | `/add/2/3` → `{"result": 5}` |

---

## Getting started

### Prerequisites

- Python 3.13+
- Docker
- Git

### Clone and run locally

```bash
git clone https://github.com/san-2101/Academy-of-ai.git
cd Academy-of-ai

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements-dev.txt
python app.py
```

Open **http://localhost:5000** in your browser.

---

## Running tests

```bash
pytest -v
```

Expected output:

```
tests/test_app.py::test_home PASSED
tests/test_app.py::test_health PASSED
tests/test_app.py::test_ready PASSED
tests/test_app.py::test_add PASSED
tests/test_app.py::test_unknown_route_returns_404 PASSED

5 passed
```

---

## Running with Docker

### Build the image

```bash
docker build -t flask-app .
```

### Run the container

```bash
docker run -d -p 5000:5000 --name flask-test flask-app
```

### Verify

```bash
curl http://localhost:5000/health    # {"status":"ok"}
docker ps                            # STATUS shows "(healthy)" after ~10-40s
docker images flask-app              # check the final image size
docker logs flask-test               # view gunicorn logs
```

### Stop and clean up

```bash
docker stop flask-test
docker rm flask-test
```

---

## CI/CD pipeline

The workflow in `.github/workflows/ci.yml` runs on **every push to `main`**.

```mermaid
flowchart LR
    A[Push to main] --> B[Checkout code]
    B --> C[Set up Python 3.13]
    C --> D[Install dependencies]
    D --> E[Run pytest]
    E -->|Tests fail| F[Pipeline stops<br/>no image built]
    E -->|Tests pass| G[Build Docker image]
    G --> H[List image]
```

| Step | What it does |
|---|---|
| **Checkout code** | Clones the repository onto the GitHub runner |
| **Set up Python** | Installs Python 3.13 and caches pip packages for faster runs |
| **Install dependencies** | Installs the app dependencies and pytest from `requirements-dev.txt` |
| **Run tests** | Runs pytest. If any test fails, the pipeline stops here |
| **Build Docker image** | Builds the image, tagged with the **commit SHA** and `latest` |
| **List images** | Confirms the image was built and shows its size |

**Why tag with the commit SHA?** Every image can be traced back to the exact commit that built it, which makes debugging and rollbacks simple.

View pipeline runs in the **Actions** tab of this repository.

---

## Dockerfile explained

The Dockerfile uses a **multi-stage build** to keep the final image small and secure.

| Stage | Base image | Purpose |
|---|---|---|
| **1. Builder** | `python:3.13` | Creates a virtual environment and installs dependencies |
| **2. Runtime** | `python:3.13-slim` | Copies only the virtual environment and app code |

Build tools and pip cache stay in the builder stage and **never reach the final image**.

Key features:

- **Layer caching:** `requirements.txt` is copied before the code, so code changes don't reinstall dependencies
- **Virtual environment:** dependencies are copied as one clean folder (`/opt/venv`)
- **Non-root user:** the container runs as `appuser`, not root
- **Gunicorn:** a production WSGI server instead of the Flask development server
- **HEALTHCHECK:** Docker checks `/health` every 30 seconds
- **`PYTHONUNBUFFERED=1`:** logs appear immediately in `docker logs`

---

## Health checks and Kubernetes probes

| Endpoint | Used by | Purpose |
|---|---|---|
| `/health` | Docker `HEALTHCHECK`, Kubernetes `livenessProbe` | Is the app alive? If not, restart it |
| `/ready` | Kubernetes `readinessProbe` | Can the app accept traffic? If not, stop sending it requests |

> **Note:** Kubernetes ignores the Dockerfile `HEALTHCHECK` and uses its own probes instead.

Example Kubernetes probe configuration:

```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 5000
  periodSeconds: 10
  failureThreshold: 3

readinessProbe:
  httpGet:
    path: /ready
    port: 5000
  periodSeconds: 5
  failureThreshold: 3
```

---

## Best practices used

- ✅ Multi-stage Docker build for a smaller image
- ✅ Non-root container user
- ✅ `.dockerignore` keeps `.git`, `.env` and test files out of the image
- ✅ Separate production and development dependencies
- ✅ Pinned dependency versions for reproducible builds
- ✅ Tests run before the image is built (quality gate)
- ✅ Images tagged with the commit SHA for traceability
- ✅ Least-privilege workflow permissions (`contents: read`)
- ✅ Separate liveness and readiness endpoints

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'app'` | Run `pytest` from the project root, where `pytest.ini` is |
| `gunicorn: not found` in the container | Check that `gunicorn` is in `requirements.txt` |
| Container shows `(unhealthy)` | Check that `/health` returns 200: `docker logs flask-test` |
| Port 5000 already in use | Use a different host port: `docker run -p 8080:5000 ...` |
| Workflow doesn't run | Check that `ci.yml` is in `.github/workflows/` at the repo root |

---

## Next steps

- [ ] Push the image to **Amazon ECR** using OIDC authentication
- [ ] Add **Trivy** image scanning to the pipeline
- [ ] Run tests on **pull requests** as well as pushes
- [ ] Deploy to **Kubernetes (EKS)** with liveness and readiness probes
- [ ] Add code linting with **ruff** or **flake8**

---

## Author

**Sandeep Pati Tripathi**
Senior AWS DevOps / Cloud Engineer
[LinkedIn](https://www.linkedin.com/in/sandeeppatitripathi/)
