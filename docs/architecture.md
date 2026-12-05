# Architecture

```mermaid
flowchart LR
  Dev[Developer] -->|PR| Git[(GitHub repo)]
  Git -->|validate.yml| CI[Kustomize + Terraform checks]
  TF[Terraform] --> EKS1[EKS dev]
  TF --> EKS2[EKS staging]
  TF --> EKS3[EKS prod]
  Git -->|watched by| A1[ArgoCD dev]
  Git -->|watched by| A2[ArgoCD staging]
  Git -->|watched by| A3[ArgoCD prod]
  A1 --> EKS1
  A2 --> EKS2
  A3 --> EKS3
```

## Promotion flow
`dev` (auto-sync) -> run **promote** -> PR to `staging` (auto-sync after merge) -> run **promote** -> PR to `prod` (CODEOWNERS review, manual Sync in ArgoCD).

## Decisions
| Decision | Choice | Why |
|---|---|---|
| Cluster topology | One cluster per environment | Hard blast-radius isolation for prod |
| GitOps tool | ArgoCD (app-of-apps) | Visual diff/sync, AppProjects for isolation |
| Config management | Kustomize overlays | Plain YAML, easy tag promotion |
| Network | VPC CNI NetworkPolicy, default-deny | No extra CNI to operate |
| Prod sync | Manual | Human gate after an approved PR |
| Cost | Spot nodes in dev, single NAT in dev/staging | Lower idle cost |
| Storage | EBS CSI driver (IRSA) + `gp3` StorageClass | Encrypted, expandable volumes; `WaitForFirstConsumer` avoids AZ mismatch |
| Secrets | External Secrets Operator + AWS Secrets Manager (IRSA) | No secrets in Git; per-env IAM scope `k8s-platform/<env>/*` |
| Image trust | cosign keyless + Kyverno `verifyImages` | Only CI-built images from `main` can run in staging/prod |
