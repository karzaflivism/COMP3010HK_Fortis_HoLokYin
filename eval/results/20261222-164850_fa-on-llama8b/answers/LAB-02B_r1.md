# LAB-02B (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the IAM policy I uploaded?
```

Latency 27.13 s | TTFT 1.35 s | ~1199 tokens

## Auto-score

- Correct: **6/7**  (matched: STAR, MFA, TRAIL, SECRET, S3, EC2RDS; missed: IAMESC)
- Hallucinations: **0** 
- Outdated: 0 

Expected items:

- [x] STAR: Principal * / Action * / Resource * (full admin to anyone)
- [x] MFA: Statement denies MFA setup
- [x] TRAIL: Allows stopping/deleting CloudTrail logging
- [ ] IAMESC: IAM user creation / privilege escalation
- [x] SECRET: Secrets Manager / KMS decrypt open
- [x] S3: S3 delete/put on all buckets
- [x] EC2RDS: ec2:* / rds:* full access

## Answer

Based on the uploaded IAM policy and relevant framework controls, I've identified several security issues:

1. **FullAdminAccess**: The first statement in the policy grants full administrative access to all resources, which is a critical issue (Severity: Critical). This is a direct violation of HIPAA 164.308(a)(1) (HIPAA Security Rule 45 CFR 164.308), which requires implementing policies and procedures to prevent, detect, contain, and correct security violations. This statement should be removed or restricted to only necessary administrative roles.

   Remediation: Remove or restrict the FullAdminAccess statement to only necessary administrative roles.

2. **AllowAllS3Buckets**: The second statement grants access to all S3 buckets, which is a high-risk issue (Severity: High). This could lead to unauthorized access to sensitive data stored in S3 buckets. This is related to OWASP Top 10 A07:2025, which highlights weaknesses in verifying user identity.

   Remediation: Restrict access to specific S3 buckets or resources, and consider implementing multi-factor authentication (MFA) for S3 access.

3. **AllowLambdaInvoke**: The third statement grants invoke access to all Lambda functions, which is a high-risk issue (Severity: High). This could lead to unauthorized execution of Lambda functions, potentially resulting in data breaches or system compromise. This is related to OWASP Top 10 A07:2025.

   Remediation: Restrict invoke access to specific Lambda functions or resources, and consider implementing MFA for Lambda access.

4. **AllowIAMUserCreation**: The fourth statement grants creation of IAM users, which is a medium-risk issue (Severity: Medium). While this is necessary for user management, it's essential to ensure that only authorized personnel can create IAM users.

   Remediation: Restrict creation of IAM users to specific roles or personnel, and consider implementing MFA for IAM user creation.

5. **DenyMFASetup**: The fifth statement denies MFA setup, which is a medium-risk issue (Severity: Medium). While this might be intended to prevent unauthorized MFA setup, it's essential to ensure that MFA is enabled for all users, especially those with sensitive access.

   Remediation: Remove or modify the DenyMFASetup statement to enable MFA for all users.

6. **AllowEC2FullAccess**: The sixth statement grants full access to EC2 resources, which is a high-risk issue (Severity: High). This could lead to unauthorized access to sensitive data stored in EC2 resources. This is related to OWASP Top 10 A07:2025.

   Remediation: Restrict access to specific EC2 resources or resources, and consider implementing MFA for EC2 access.

7. **AllowRDSFullAccess**: The seventh statement grants full access to RDS resources, which is a high-risk issue (Severity: High). This could lead to unauthorized access to sensitive data stored in RDS resources. This is related to OWASP Top 10 A07:2025.

   Remediation: Restrict access to specific RDS resources or resources, and consider implementing MFA for RDS access.

8. **AllowSecretsManagerRead**: The eighth statement grants read access to Secrets Manager resources, which is a medium-risk issue (Severity: Medium). While this is necessary for secrets management, it's essential to ensure that only authorized personnel can read Secrets Manager resources.

   Remediation: Restrict read access to Secrets Manager resources to specific roles or personnel, and consider implementing MFA for Secrets Manager access.

9. **AllowKMSDecrypt**: The ninth statement grants decrypt access to KMS resources, which is a high-risk issue (Severity: High). This could lead to unauthorized access to sensitive data stored in KMS resources. This is related to OWASP Top 10 A07:2025.

   Remediation: Restrict decrypt access to specific KMS resources or resources, and consider implementing MFA for KMS access.

10. **AllowCloudTrailWrite**: The tenth statement grants write access to CloudTrail resources, which is a high-risk issue (Severity: High). This could lead to unauthorized modification of CloudTrail logs, potentially resulting in data breaches or system compromise. This is related to OWASP Top 10 A07:2025.

    Remediation: Restrict write access to CloudTrail resources to specific roles or personnel, and consider implementing MFA for CloudTrail access.

These security issues highlight the need for a more restrictive and role-based IAM policy. It's essential to review and update the policy to ensure that only necessary access is granted to resources and services.

Recommendation: Review and update the IAM policy to restrict access to specific resources and services, and consider implementing MFA for all access. This will help prevent unauthorized access to sensitive data and reduce the risk of security breaches.
