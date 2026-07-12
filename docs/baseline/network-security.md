# Network Security Baseline

## SEC-002 Unrestricted SSH Access

Security groups must not allow SSH (TCP 22) from 0.0.0.0/0 or ::/0. This exposes instances to brute-force attacks worldwide.

**Remediation:** Restrict SSH to corporate IP ranges, use AWS Systems Manager Session Manager, or deploy a bastion host with strict ingress rules.

**References:** CIS AWS Foundations Benchmark 4.1, NIST 800-53 SC-7.

## SEC-008 Open Database Ports

Database ports (3306 MySQL, 5432 PostgreSQL, 1433 SQL Server) must never be exposed to the public internet.

**Remediation:** Place databases in private subnets. Allow ingress only from application tier security groups.

## SEC-006 RDS Public Accessibility

RDS instances should have `publicly_accessible = false`. Public RDS endpoints are frequently scanned and attacked.

**Remediation:** Use VPC private subnets and VPC endpoints for administrative access via VPN or SSM.
