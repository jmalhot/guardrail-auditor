# Identity, Secrets, and Audit Baseline

## SEC-004 Hardcoded Secrets

Infrastructure code must never contain passwords, API keys, or private keys. Secrets in version control are exposed permanently in git history.

**Remediation:** Use AWS Secrets Manager, SSM Parameter Store (SecureString), Azure Key Vault, or Terraform variables marked `sensitive = true` sourced from CI/CD secrets.

## SEC-005 Overly Permissive IAM

IAM policies granting `Action: "*"` on `Resource: "*"` violate least-privilege principles and enable full account compromise if credentials leak.

**Remediation:** Scope actions to required API calls and resources. Use IAM Access Analyzer to identify unused permissions.

## SEC-007 CloudTrail Logging

AWS CloudTrail must be enabled in all regions with log file validation. Without audit logs, security incidents cannot be investigated.

**Remediation:** Deploy a multi-region CloudTrail writing to an encrypted, private S3 bucket with MFA delete protection on the log bucket.
