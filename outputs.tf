output "cluster_name" { value = module.eks.cluster_name }
output "cluster_endpoint" { value = module.eks.cluster_endpoint }
output "cluster_ca" { value = module.eks.cluster_certificate_authority_data }
output "oidc_provider_arn" { value = module.eks.oidc_provider_arn }
output "ebs_csi_role_arn" { value = module.ebs_csi_irsa.iam_role_arn }
output "external_secrets_role_arn" { value = module.external_secrets_irsa.iam_role_arn }
