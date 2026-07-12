# CIS / AWS Security Baseline — S3 Storage

## SEC-001 Public S3 Bucket ACL

S3 buckets must not allow public-read or public-read-write ACLs. Public buckets are a leading cause of data breaches.

**Remediation:** Enable S3 Block Public Access at account and bucket level. Use bucket policies with least privilege. Prefer private ACLs with IAM-based access.

**References:** CIS AWS Foundations Benchmark 2.1.1, AWS Well-Architected Security Pillar.

## SEC-003 S3 Encryption

All S3 buckets should have default encryption enabled (SSE-S3 or SSE-KMS).

**Remediation:** Configure `aws_s3_bucket_server_side_encryption_configuration` in Terraform or enable default encryption in the AWS console.

## SEC-009 S3 Public Access Block

Every S3 bucket should have `aws_s3_bucket_public_access_block` configured with all four settings set to true.

**Remediation:** Add a public access block resource for every bucket, even when ACL is private, as defense in depth.
