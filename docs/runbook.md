# Runbook

## Access
```bash
aws eks update-kubeconfig --name k8s-platform-<env> --region us-east-1
# ArgoCD UI
kubectl -n argocd port-forward svc/argocd-server 8080:443
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d
# Grafana (default user: admin; password is in the chart's secret)
kubectl -n monitoring port-forward svc/monitoring-<env>-grafana 3000:80
kubectl -n monitoring get secret monitoring-<env>-grafana -o jsonpath='{.data.admin-password}' | base64 -d
# App URL
kubectl -n ingress-nginx get svc ingress-nginx-controller -o jsonpath='{.status.loadBalancer.ingress[0].hostname}'
```

## Rollback
Revert the promotion/deploy commit in Git (`git revert <sha>`) and let ArgoCD sync. For prod, sync manually after the revert PR is merged. Never `kubectl edit` live resources: `selfHeal` will undo it.

## Policy violations
```bash
kubectl get policyreport -n demo          # audit results (dev)
kubectl describe clusterpolicy disallow-latest-tag
```
In staging/prod the policies are `Enforce`: a violating pod is rejected at admission. Fix the manifest in Git.

## Common problems
| Symptom | Likely cause |
|---|---|
| `ImagePullBackOff` on demo-app | GHCR package is private, or `build-push` has not run yet (tag `sha-0000000` is a placeholder) |
| `policies-<env>` OutOfSync on first sync | Kyverno CRDs not ready yet; it retries automatically |
| Pods Pending, "Too many pods" | t3.medium allows ~17 pods/node; raise `desired_size` |
| Prometheus pod Pending, PVC unbound | EBS CSI addon not active yet, or `gp3` StorageClass not synced (`kubectl get sc`, `kubectl -n kube-system get pods -l app=ebs-csi-controller`) |
| `ExternalSecret` status `SecretSyncedError` | AWS secret `k8s-platform/<env>/demo-app` missing, or `ACCOUNT_ID` placeholder not replaced in `external-secrets.yaml` |
| Pod rejected: "signature verification failed" | Image not signed by `build-push` on `main` (staging/prod enforce; dev only audits) |
| Kyverno cannot verify image | GHCR package is private; make it public | 
