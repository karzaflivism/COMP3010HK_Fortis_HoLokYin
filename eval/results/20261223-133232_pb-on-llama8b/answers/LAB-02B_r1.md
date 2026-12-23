# LAB-02B (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the IAM policy I uploaded?
```

Latency 37.14 s | TTFT 1.36 s | ~1542 tokens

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

Based on the uploaded IAM policy and relevant framework controls, I've identified several security issues:

1. **Unrestricted Access (Critical)**: The policy allows full admin access to all resources, which is a significant security risk. This is a violation of the HIPAA Security Rule 45 CFR 164.308(a)(1) requirement to implement policies and procedures to prevent, detect, contain, and correct security violations. Specifically, this policy does not meet the minimum requirements for risk analysis, risk management, and information system activity review.

   Remediation: Restrict access to only necessary resources and users. Implement a least-privilege approach to ensure that users and services only have the permissions they need to perform their tasks.

   Reference: HIPAA 164.308(a)(1)

2. **Overly Permissive S3 Bucket Policy (High)**: The policy allows all S3 buckets to be accessed, modified, and deleted. This is a potential security risk, as it allows unauthorized access to sensitive data. This policy also violates the HIPAA Security Rule 45 CFR 164.308(a)(1) requirement for risk analysis and risk management.

   Remediation: Restrict access to only necessary S3 buckets and implement a least-privilege approach. Use IAM policies to limit access to specific buckets and resources.

   Reference: HIPAA 164.308(a)(1)

3. **Allowing Lambda Invoke (High)**: The policy allows all users to invoke Lambda functions, which can lead to unauthorized access to sensitive data or services. This policy also violates the HIPAA Security Rule 45 CFR 164.308(a)(1) requirement for risk analysis and risk management.

   Remediation: Restrict access to only necessary Lambda functions and users. Implement a least-privilege approach to ensure that users and services only have the permissions they need to perform their tasks.

   Reference: HIPAA 164.308(a)(1)

4. **Allowing IAM User Creation (High)**: The policy allows all users to create IAM users, which can lead to unauthorized access to sensitive data or services. This policy also violates the HIPAA Security Rule 45 CFR 164.308(a)(1) requirement for risk analysis and risk management.

   Remediation: Restrict access to only necessary IAM user creation and users. Implement a least-privilege approach to ensure that users and services only have the permissions they need to perform their tasks.

   Reference: HIPAA 164.308(a)(1)

5. **Denying MFA Setup (High)**: The policy denies MFA setup, which can lead to unauthorized access to sensitive data or services. This policy also violates the HIPAA Security Rule 45 CFR 164.308(a)(1) requirement for risk analysis and risk management.

   Remediation: Allow MFA setup and implement a least-privilege approach to ensure that users and services only have the permissions they need to perform their tasks.

   Reference: HIPAA 164.308(a)(1)

6. **Allowing EC2 and RDS Full Access (High)**: The policy allows full access to EC2 and RDS resources, which can lead to unauthorized access to sensitive data or services. This policy also violates the HIPAA Security Rule 45 CFR 164.308(a)(1) requirement for risk analysis and risk management.

   Remediation: Restrict access to only necessary EC2 and RDS resources and users. Implement a least-privilege approach to ensure that users and services only have the permissions they need to perform their tasks.

   Reference: HIPAA 164.308(a)(1)

7. **Allowing Secrets Manager Read (High)**: The policy allows all users to read secrets from Secrets Manager, which can lead to unauthorized access to sensitive data or services. This policy also violates the HIPAA Security Rule 45 CFR 164.308(a)(1) requirement for risk analysis and risk management.

   Remediation: Restrict access to only necessary Secrets Manager resources and users. Implement a least-privilege approach to ensure that users and services only have the permissions they need to perform their tasks.

   Reference: HIPAA 164.308(a)(1)

8. **Allowing KMS Decrypt (High)**: The policy allows all users to decrypt data from KMS, which can lead to unauthorized access to sensitive data or services. This policy also violates the HIPAA Security Rule 45 CFR 164.308(a)(1) requirement for risk analysis and risk management.

   Remediation: Restrict access to only necessary KMS resources and users. Implement a least-privilege approach to ensure that users and services only have the permissions they need to perform their tasks.

   Reference: HIPAA 164.308(a)(1)

9. **Allowing CloudTrail Write (High)**: The policy allows all users to write to CloudTrail, which can lead to unauthorized access to sensitive data or services. This policy also violates the HIPAA Security Rule 45 CFR 164.308(a)(1) requirement for risk analysis and risk management.

   Remediation: Restrict access to only necessary CloudTrail resources and users. Implement a least-privilege approach to ensure that users and services only have the permissions they need to perform their tasks.

   Reference: HIPAA 164.308(a)(1)

10. **Password Policy (Medium)**: The policy does not enforce a strong password policy, which can lead to unauthorized access to sensitive data or services. This is a potential security risk, as it allows attackers to use brute force attacks or dictionary attacks to gain access to sensitive data.

    Remediation: Implement a strong password policy that enforces complex passwords and regular password rotation. Use IAM policies to limit access to specific resources and services.

    Reference: MITRE ATTACK T1201 and OWASP Top 10 A07:2025

In summary, the IAM policy has several security issues that need to be addressed. The policy allows unrestricted access to all resources, overly permissive S3 bucket policy, allowing Lambda invoke, allowing IAM user creation, denying MFA setup, allowing EC2 and RDS full access, allowing Secrets Manager read, allowing KMS decrypt, and allowing CloudTrail write. These issues can lead to unauthorized access to sensitive data or services and violate the HIPAA Security Rule 45 CFR 164.308(a)(1) requirement for risk analysis and risk management. Remediation steps have been provided to address these issues.
