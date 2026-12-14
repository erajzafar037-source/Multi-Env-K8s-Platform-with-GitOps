# Multi-Env K8s Platform with GitOps

<div align="center">
  <img src="assets/kubernetes-gitops-banner.svg" alt="Multi-environment Kubernetes GitOps project banner" width="100%"/>
</div>

Production-style Kubernetes platform on **AWS EKS** with **Terraform**, **ArgoCD** (app-of-apps), strict **dev / staging / prod** separation, **RBAC**, default-deny **NetworkPolicies**, and PR-based **automated promotion**.

![Kubernetes GitOps architecture](docs/architecture.svg)

See [docs/architecture.md](docs/architecture.md) for the detailed design decisions and [docs/runbook.md](docs/runbook.md) for operational guidance.

## Layout
```
terraform/   modules (vpc, eks, argocd) + envs/{dev,staging,prod}
gitops/      clusters/<env> (ArgoCD root contents), platform/ (namespace, netpol, quota, RBAC)
apps/        demo-app base + overlays/<env>
.github/     validate.yml (CI), promote.yml (promotion PRs), CODEOWNERS
```

## Bootstrap (per environment)
Prereqs: AWS CLI, Terraform >= 1.6, kubectl, an S3 bucket for Terraform state.

```bash
# 1. Edit terraform/envs/dev/main.tf -> backend bucket name
cd terraform/envs/dev
terraform init && terraform apply

# 2. Connect
$(terraform output -raw kubeconfig_cmd)

# 3. ArgoCD is installed and already syncing gitops/clusters/dev
kubectl -n argocd get applications
kubectl -n argocd port-forward svc/argocd-server 8080:443
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d
```
Repeat for `staging` and `prod`. Run `terraform destroy` on dev when idle to save cost.

## Promotion
1. Change the image tag in `apps/demo-app/overlays/dev/kustomization.yaml` via PR; ArgoCD auto-deploys to dev.
2. Actions -> **promote** (dev -> staging) opens a PR; merge it and staging auto-deploys.
3. Actions -> **promote** (staging -> prod) opens a PR; CODEOWNERS approval required; sync manually in ArgoCD.

## Security features
- Pod Security Standards `restricted` on the app namespace
- Default-deny NetworkPolicy + explicit allows (DNS, ingress controller)
- RBAC: IAM roles -> Kubernetes groups (`developers`, `sre`, `viewers`); developers write only in dev
- Non-root, read-only root FS, dropped capabilities, resource limits, HPA, PDB
- One ArgoCD AppProject per environment restricting repos and destinations

## Roadmap
- External Secrets Operator + AWS Secrets Manager
- Kyverno policies (no `latest`, signed images)
- kube-prometheus-stack + alerts
- Argo Rollouts canary for prod
- AKS + Flux variant
