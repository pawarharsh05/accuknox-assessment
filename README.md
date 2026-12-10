# Wisecow on Kubernetes

Wisecow app containerised with Docker, deployed on Kubernetes, built and deployed by GitHub Actions, served over HTTPS.

## What is in here
- `Dockerfile` - image for `wisecow.sh`
- `k8s/` - deployment, service and ingress (TLS)
- `.github/workflows/ci-cd.yaml` - builds the image, pushes it to GHCR, deploys to the cluster
- `tls/generate-cert.sh` - self-signed certificate stored as a Kubernetes secret
- `scripts/` - Problem 2: `system_health.py` and `app_health_checker.py`

## Run locally (kind)
```bash
kind create cluster
kubectl apply -f https://kind.sigs.k8s.io/examples/ingress/deploy-ingress-nginx.yaml
./tls/generate-cert.sh
kubectl apply -f k8s/
kubectl port-forward -n ingress-nginx svc/ingress-nginx-controller 8443:443
curl -k --resolve wisecow.local:8443:127.0.0.1 https://wisecow.local:8443
```

## CI/CD
Pushing to `main` builds and pushes `ghcr.io/<owner>/wisecow` and then updates the deployment.
Needs a `KUBE_CONFIG` repo secret (base64 kubeconfig).

## Scripts
```bash
pip install -r scripts/requirements.txt
python3 scripts/system_health.py --once
python3 scripts/app_health_checker.py http://localhost:4499 --once
```