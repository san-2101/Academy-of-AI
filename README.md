# Flask CI/CD Demo

A small Flask API with a multi-stage Dockerfile and a GitHub Actions pipeline that tests and builds the image on every push to `main`.

## Project structure

```
flask-cicd-demo/
├── .github/workflows/ci.yml   # GitHub Actions pipeline
├── tests/test_app.py          # pytest tests
├── app.py                     # Flask application
├── requirements.txt           # Production dependencies
├── requirements-dev.txt       # Production + test dependencies
├── pytest.ini                 # pytest settings
├── Dockerfile                 # Multi-stage build
├── .dockerignore
└── .gitignore
```

## Endpoints

| Route | Purpose |
|---|---|
| `/` | Hello message |
| `/health` | Liveness check (Docker HEALTHCHECK, Kubernetes livenessProbe) |
| `/ready` | Readiness check (Kubernetes readinessProbe) |
| `/add/<a>/<b>` | Returns a + b |

## Run locally

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
pytest -v
python app.py                   # http://localhost:5000
```

## Run with Docker

```bash
docker build -t flask-app .
docker run -d -p 5000:5000 --name flask-test flask-app
curl http://localhost:5000/health
docker ps                       # STATUS shows (healthy) after ~10-40s
docker images flask-app         # check image size
```

## CI/CD pipeline

On every push to `main`, GitHub Actions:

1. Checks out the code
2. Sets up Python 3.13 (with pip caching)
3. Installs dependencies
4. Runs pytest (the pipeline stops here if any test fails)
5. Builds the Docker image, tagged with the commit SHA and `latest`
6. Lists the built image

See the **Actions** tab in GitHub for run results.
