from dataclasses import dataclass, field


@dataclass
class SecurityRule:
    rule_id: str
    title: str
    description: str
    severity: str
    resource_type: str
    patterns: list[str]
    remediation: str
    file_extensions: tuple[str, ...] = (".tf", ".json", ".yaml", ".yml")


@dataclass
class RawFinding:
    rule_id: str
    title: str
    description: str
    severity: str
    resource_type: str
    resource_name: str
    file_path: str
    line_number: int | None
    remediation: str
    matched_line: str = ""


SECURITY_BASELINE: list[SecurityRule] = [
    SecurityRule(
        rule_id="SEC-001",
        title="Public S3 Bucket ACL",
        description="S3 bucket configured with public-read or public-read-write ACL.",
        severity="critical",
        resource_type="aws_s3_bucket",
        patterns=["acl", "public-read", "public-read-write", "PublicRead", "PublicReadWrite"],
        remediation="Set bucket ACL to private and enable Block Public Access. Use bucket policies with least privilege.",
    ),
    SecurityRule(
        rule_id="SEC-002",
        title="Unrestricted SSH Access",
        description="Security group allows SSH (port 22) from 0.0.0.0/0 or ::/0.",
        severity="critical",
        resource_type="aws_security_group",
        patterns=["0.0.0.0/0", "::/0", "from_port", "22", "cidr_blocks"],
        remediation="Restrict SSH to known corporate IP ranges or use AWS SSM Session Manager instead of direct SSH.",
    ),
    SecurityRule(
        rule_id="SEC-003",
        title="Unencrypted S3 Bucket",
        description="S3 bucket missing server-side encryption configuration.",
        severity="high",
        resource_type="aws_s3_bucket",
        patterns=["aws_s3_bucket", "server_side_encryption_configuration"],
        remediation="Enable default encryption with SSE-S3 or SSE-KMS on all S3 buckets.",
        file_extensions=(".tf",),
    ),
    SecurityRule(
        rule_id="SEC-004",
        title="Hardcoded Secrets in IaC",
        description="Potential hardcoded password, API key, or secret detected in infrastructure code.",
        severity="critical",
        resource_type="generic",
        patterns=[
            "password",
            "secret",
            "api_key",
            "apikey",
            "access_key",
            "private_key",
            "AKIA",
        ],
        remediation="Use AWS Secrets Manager, SSM Parameter Store, or Terraform variables with sensitive=true. Never commit secrets.",
    ),
    SecurityRule(
        rule_id="SEC-005",
        title="Overly Permissive IAM Policy",
        description="IAM policy grants Action '*' on Resource '*'.",
        severity="critical",
        resource_type="aws_iam_policy",
        patterns=['Action": "*"', "Action = \"*\"", "Resource = \"*\"", 'Resource": "*"'],
        remediation="Apply least-privilege IAM policies scoped to specific actions and resources.",
    ),
    SecurityRule(
        rule_id="SEC-006",
        title="RDS Publicly Accessible",
        description="RDS instance configured as publicly accessible.",
        severity="high",
        resource_type="aws_db_instance",
        patterns=["publicly_accessible", "PubliclyAccessible", "true"],
        remediation="Set publicly_accessible=false and place RDS in private subnets with VPC security groups.",
    ),
    SecurityRule(
        rule_id="SEC-007",
        title="Missing CloudTrail Logging",
        description="No CloudTrail resource found — audit logging may be disabled.",
        severity="medium",
        resource_type="aws_cloudtrail",
        patterns=["aws_cloudtrail", "AWS::CloudTrail::Trail"],
        remediation="Enable CloudTrail in all regions with log file validation and S3/KMS encryption.",
        file_extensions=(".tf", ".json", ".yaml", ".yml"),
    ),
    SecurityRule(
        rule_id="SEC-008",
        title="Open Database Port to Internet",
        description="Security group allows database ports (3306, 5432, 1433) from 0.0.0.0/0.",
        severity="critical",
        resource_type="aws_security_group",
        patterns=["3306", "5432", "1433", "0.0.0.0/0"],
        remediation="Restrict database access to application tier security groups only. Never expose DB ports publicly.",
    ),
    SecurityRule(
        rule_id="SEC-009",
        title="Missing S3 Public Access Block",
        description="S3 bucket missing public access block configuration.",
        severity="high",
        resource_type="aws_s3_bucket",
        patterns=["aws_s3_bucket_public_access_block", "PublicAccessBlockConfiguration"],
        remediation="Enable S3 Block Public Access at bucket and account level.",
        file_extensions=(".tf", ".json", ".yaml", ".yml"),
    ),
    SecurityRule(
        rule_id="SEC-010",
        title="Unencrypted EBS Volume",
        description="EBS volume or block device missing encryption flag.",
        severity="medium",
        resource_type="aws_ebs_volume",
        patterns=["encrypted", "false"],
        remediation="Set encrypted=true on all EBS volumes and enable default EBS encryption at account level.",
    ),
]

SEVERITY_WEIGHTS = {
    "critical": 25,
    "high": 15,
    "medium": 8,
    "low": 3,
    "info": 1,
}
