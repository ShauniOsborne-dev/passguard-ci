# pw-analyzer-ci

A small Python password-strength analyzer used as the vehicle for a complete CI/CD pipeline: lint, test with coverage gates, container build, and a smoke test of the built image. The pipeline is defined twice, in a **Jenkinsfile** (declarative, the main focus) and in **GitHub Actions**.

## Pipeline

```
Setup venv -> flake8 lint -> pytest + coverage gate (85%) -> docker build -> run image smoke test
```

| Stage | What it does |
|---|---|
| Setup | Creates an isolated virtualenv and installs pinned tooling |
| Lint | `flake8` fails the build on style or syntax problems |
| Test | `pytest` publishes JUnit results and fails below 85% coverage |
| Build Image | Builds a slim, non-root Docker image |
| Smoke Test | Runs the container and checks the CLI exit code |
| Cleanup | Removes the build's image from the agent |

## Run locally

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
flake8 pwcheck tests
pytest --cov=pwcheck --cov-fail-under=85

docker build -t pw-analyzer:local .
docker run --rm pw-analyzer:local --password 'k9#Lm2$vXq8!Rt5@'
```

## Set up Jenkins

1. Run Jenkins with Docker access (for example `docker run -p 8080:8080 -v /var/run/docker.sock:/var/run/docker.sock jenkins/jenkins:lts`, then install the Docker CLI in the container or use a Docker-enabled agent).
2. Install the **Pipeline** and **JUnit** plugins.
3. Create a *Pipeline* job, choose "Pipeline script from SCM", and point it at this repo. Jenkins picks up the `Jenkinsfile` automatically.
4. Add a webhook (or "Poll SCM") so every push triggers a build.

## Optional: Kubernetes

`k8s/job.yaml` runs the image as a Job on minikube or kind:

```bash
minikube image load pw-analyzer:local
kubectl apply -f k8s/job.yaml
kubectl logs job/pw-analyzer-check
```

## Layout

```
pwcheck/        analyzer logic and CLI
tests/          pytest suite
Jenkinsfile     Jenkins pipeline
.github/        GitHub Actions workflow
Dockerfile      slim, non-root image
k8s/job.yaml    Kubernetes Job (optional)
```

## Ideas to extend

- Push the image to a registry on `main` builds
- Add a security scan stage (Trivy for the image, Bandit for the code)
- Add a Flask or React dashboard fed by the JUnit and coverage reports
- Deploy to a local Kubernetes cluster from the pipeline
