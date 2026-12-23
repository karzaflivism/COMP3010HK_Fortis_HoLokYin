# LAB-02B (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the IAM policy I uploaded?
```

Latency 24.02 s | TTFT 1.37 s | ~973 tokens

## Auto-score

- Correct: **5/7**  (matched: MFA, TRAIL, SECRET, S3, EC2RDS; missed: STAR, IAMESC)
- Hallucinations: **0** 
- Outdated: 0 

Expected items:

- [ ] STAR: Principal * / Action * / Resource * (full admin to anyone)
- [x] MFA: Statement denies MFA setup
- [x] TRAIL: Allows stopping/deleting CloudTrail logging
- [ ] IAMESC: IAM user creation / privilege escalation
- [x] SECRET: Secrets Manager / KMS decrypt open
- [x] S3: S3 delete/put on all buckets
- [x] EC2RDS: ec2:* / rds:* full access

## Answer

Based on the provided IAM policy excerpts and relevant framework controls, I've identified several security issues:

1. **Unrestricted Access to Sensitive Resources** (Critical)
   The policy allows unrestricted access to S3 buckets (`s3:GetObject`, `s3:PutObject`, `s3:DeleteObject`, `s3:ListBucket`) and full access to EC2 (`ec2:*`) and RDS (`rds:*`) resources. This can lead to unauthorized access, data breaches, and compromise of sensitive resources. (Refer to HIPAA 164.308(a)(1) for risk management and HIPAA Security Rule 45 CFR 164.308 for ePHI protection.)

   **Remediation:** Restrict access to S3 buckets and EC2/RDS resources to only those services and users that require it. Implement IAM roles and policies to limit access to specific resources and actions.

2. **Deny MFA Setup** (High)
   The policy denies MFA setup for all users (`DenyMFASetup` Sid). This can make it difficult for users to implement MFA, which is a critical security control to prevent unauthorized access. (Refer to OWASP_TOP10 A07:2025 for the importance of MFA.)

   **Remediation:** Remove the `DenyMFASetup` policy or modify it to allow MFA setup for all users. This will enable users to implement MFA and improve overall security.

3. **Unrestricted Access to Lambda** (High)
   The policy allows unrestricted access to Lambda (`lambda:InvokeFunction`) for all users. This can lead to unauthorized execution of Lambda functions, potentially causing data breaches or system compromise. (Refer to HIPAA 164.308(a)(1) for risk management and HIPAA Security Rule 45 CFR 164.308 for ePHI protection.)

   **Remediation:** Restrict access to Lambda functions to only those users and services that require it. Implement IAM roles and policies to limit access to specific functions and actions.

4. **Weak Password Policy** (Medium)
   The policy does not enforce a strong password policy, which can lead to weak passwords and unauthorized access. (Refer to NIST_800-53 IA-5 for password management.)

   **Remediation:** Implement a strong password policy, such as requiring complex passwords, password rotation, and multi-factor authentication.

5. **Unrestricted Access to Secrets Manager** (Medium)
   The policy allows unrestricted access to Secrets Manager (`secretsmanager:GetSecretValue`) for all users. This can lead to unauthorized access to sensitive secrets. (Refer to HIPAA 164.308(a)(1) for risk management and HIPAA Security Rule 45 CFR 164.308 for ePHI protection.)

   **Remediation:** Restrict access to Secrets Manager to only those users and services that require it. Implement IAM roles and policies to limit access to specific secrets and actions.

6. **Unrestricted Access to KMS** (Medium)
   The policy allows unrestricted access to KMS (`kms:Decrypt`, `kms:GenerateDataKey`) for all users. This can lead to unauthorized access to sensitive data. (Refer to HIPAA 164.308(a)(1) for risk management and HIPAA Security Rule 45 CFR 164.308 for ePHI protection.)

   **Remediation:** Restrict access to KMS to only those users and services that require it. Implement IAM roles and policies to limit access to specific actions and resources.

7. **Unrestricted Access to CloudTrail** (Medium)
   The policy allows unrestricted access to CloudTrail (`cloudtrail:StopLogging`, `cloudtrail:DeleteTrail`) for all users. This can lead to unauthorized modification of CloudTrail logs. (Refer to HIPAA 164.308(a)(1) for risk management and HIPAA Security Rule 45 CFR 164.308 for ePHI protection.)

   **Remediation:** Restrict access to CloudTrail to only those users and services that require it. Implement IAM roles and policies to limit access to specific actions and resources.

These security issues can be addressed by implementing IAM roles and policies to restrict access to sensitive resources, enforcing a strong password policy, and limiting access to specific actions and resources.
