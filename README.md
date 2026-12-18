# Wisecow on Kubernetes

Wisecow app containerised with Docker, deployed on Kubernetes, built and deployed by GitHub Actions, served over HTTPS.

## What is in here
- `Dockerfile` - image for `wisecow.sh`
- `k8s/` - deployment, service and ingress (TLS)
- `.github/workflows/ci-cd.yaml` - builds the image, pushes it to GHCR, deploys to the cluster
- `tls/generate-cert.sh` - self-signed certificate stored as a Kubernetes secret
- `scripts/` - Problem 2: `system_health.py` and `app_health_checker.py`

## Run locally (Kind + Traefik)

This project uses a local Kind cluster with Traefik as the Kubernetes Ingress controller. It does not use k3s or ingress-nginx.

Prerequisites: Docker Desktop, Kind, kubectl and Helm.

Create the Kind cluster:

```bash
kind create cluster
```

Install Traefik:

```bash
helm repo add traefik https://traefik.github.io/charts
helm repo update

helm upgrade --install traefik traefik/traefik \
  --namespace traefik \
  --create-namespace \
  --set ingressClass.enabled=true \
  --set ingressClass.name=traefik \
  --set providers.kubernetesIngress.enabled=true \
  --set service.spec.type=ClusterIP \
  --set ports.web.http.redirections.entryPoint.to=websecure \
  --set ports.web.http.redirections.entryPoint.scheme=https \
  --wait
```

Generate a self-signed TLS certificate and create the `wisecow-tls` Kubernetes Secret:

```bash
bash tls/generate-cert.sh
```

Deploy the application:

```bash
kubectl apply -f k8s/
kubectl get pods,svc,ingress
```

TLS terminates at Traefik. The Wisecow container itself serves plain HTTP on port 4499.

Forward Traefik's HTTPS port:

```bash
kubectl port-forward -n traefik svc/traefik 8443:443
```

In another terminal, test HTTPS:

```bash
curl -k --resolve wisecow.local:8443:127.0.0.1 https://wisecow.local:8443
```

The certificate is self-signed, so `-k` skips certificate trust validation for this local test. Browsers may show a security warning because the certificate is not issued by a trusted Certificate Authority. This is expected for local testing. For production, use a trusted certificate, such as one issued by Let's Encrypt, with certificate management automated through cert-manager.

TLS encryption covers the connection from the client to Traefik. Traffic from Traefik to the Wisecow pod uses plain HTTP inside the Kubernetes cluster. Therefore, this setup does not provide end-to-end TLS encryption.

## CI/CD

Pushing to `main` triggers the GitHub Actions workflow.

1. The `build-and-push` job runs on GitHub-hosted `ubuntu-latest`, builds multi-platform Docker images for `linux/amd64` and `linux/arm64`, and pushes them to GHCR:
   - `ghcr.io/pawarharsh05/accuknox-assessment:latest`
   - `ghcr.io/pawarharsh05/accuknox-assessment:<commit-sha>`

2. The `deploy` job runs on a self-hosted `macOS ARM64` GitHub Actions runner. It uses the runner machine's existing kubeconfig (Kind context), applies the Kubernetes manifests, updates the Deployment to the commit-SHA image, and waits for rollout completion.

No `KUBE_CONFIG` repository secret is used. The self-hosted runner must be online, and Docker Desktop, Kind, Traefik and the `wisecow-tls` Secret must already be available before deployment.

The GHCR package must be Public for reviewers to pull the image without authentication.

## Scripts

Create a Python virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r scripts/requirements.txt
```

Run the system health monitor:

```bash
python3 scripts/system_health.py --once
```

For the application health checker, start the Service port-forward in another terminal:

```bash
kubectl port-forward svc/wisecow 4499:80
```

Then run a one-time check:

```bash
python3 scripts/app_health_checker.py http://127.0.0.1:4499 --once
```

For continuous monitoring, configure a positive timeout and polling interval (both are measured in seconds):

```bash
python3 scripts/app_health_checker.py http://127.0.0.1:4499 --timeout 5 --interval 15
```

The checker exits with status `0` when a one-time check succeeds and `1` when the endpoint is unavailable. Invalid zero, negative, or non-integer timeout and interval values are rejected before monitoring starts.

Run the argument-validation unit tests from the repository root:

```bash
python3 -m unittest discover -s tests -v
```
