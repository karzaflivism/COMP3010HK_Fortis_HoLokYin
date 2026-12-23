# LAB-02B (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the IAM policy I uploaded?
```

Latency 33.66 s | TTFT 1.37 s | ~1471 tokens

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

Based on the uploaded IAM policy and relevant framework controls, I have identified several security issues:

1. **Overly permissive policy** (Critical): The policy allows full access to all resources for all principals, which is a significant security risk. This is a direct violation of the HIPAA Security Rule 45 CFR 164.308, which requires implementing policies and procedures to prevent, detect, contain, and correct security violations.

   Reference: HIPAA 164.308(a)(1)

   Remediation: Restrict access to only necessary resources and principals. Implement a least-privilege approach to ensure that each principal has only the necessary permissions to perform their tasks.

2. **AllowAllS3Buckets policy** (High): This policy allows all principals to read, write, delete, and list all S3 buckets. This is a significant security risk, as it allows unauthorized access to sensitive data.

   Reference: HIPAA 164.308(a)(1)

   Remediation: Restrict access to only necessary S3 buckets and resources. Implement a least-privilege approach to ensure that each principal has only the necessary permissions to perform their tasks.

3. **AllowLambdaInvoke policy** (High): This policy allows all principals to invoke Lambda functions, which can lead to unauthorized access to sensitive data or execution of malicious code.

   Reference: HIPAA 164.308(a)(1)

   Remediation: Restrict access to only necessary Lambda functions and resources. Implement a least-privilege approach to ensure that each principal has only the necessary permissions to perform their tasks.

4. **AllowIAMUserCreation policy** (High): This policy allows all principals to create new IAM users, which can lead to unauthorized access to sensitive data or creation of malicious accounts.

   Reference: HIPAA 164.308(a)(1)

   Remediation: Restrict access to only necessary IAM user creation and management tasks. Implement a least-privilege approach to ensure that each principal has only the necessary permissions to perform their tasks.

5. **DenyMFASetup policy** (High): This policy denies all principals from setting up MFA, which is a security best practice to prevent unauthorized access to sensitive data.

   Reference: HIPAA 164.308(a)(1)

   Remediation: Allow all principals to set up MFA to ensure that all users have a secure authentication mechanism in place.

6. **AllowEC2FullAccess policy** (High): This policy allows all principals to access all EC2 resources, which can lead to unauthorized access to sensitive data or creation of malicious instances.

   Reference: HIPAA 164.308(a)(1)

   Remediation: Restrict access to only necessary EC2 resources and resources. Implement a least-privilege approach to ensure that each principal has only the necessary permissions to perform their tasks.

7. **AllowRDSFullAccess policy** (High): This policy allows all principals to access all RDS resources, which can lead to unauthorized access to sensitive data or creation of malicious instances.

   Reference: HIPAA 164.308(a)(1)

   Remediation: Restrict access to only necessary RDS resources and resources. Implement a least-privilege approach to ensure that each principal has only the necessary permissions to perform their tasks.

8. **AllowSecretsManagerRead policy** (Medium): This policy allows all principals to read secrets from Secrets Manager, which can lead to unauthorized access to sensitive data.

   Reference: HIPAA 164.308(a)(1)

   Remediation: Restrict access to only necessary Secrets Manager resources and resources. Implement a least-privilege approach to ensure that each principal has only the necessary permissions to perform their tasks.

9. **AllowKMSDecrypt policy** (Medium): This policy allows all principals to decrypt data using KMS, which can lead to unauthorized access to sensitive data.

   Reference: HIPAA 164.308(a)(1)

   Remediation: Restrict access to only necessary KMS resources and resources. Implement a least-privilege approach to ensure that each principal has only the necessary permissions to perform their tasks.

10. **AllowCloudTrailWrite policy** (Medium): This policy allows all principals to write to CloudTrail, which can lead to unauthorized access to sensitive data or creation of malicious trails.

    Reference: HIPAA 164.308(a)(1)

    Remediation: Restrict access to only necessary CloudTrail resources and resources. Implement a least-privilege approach to ensure that each principal has only the necessary permissions to perform their tasks.

Additionally, the policy allows for password policy access, which can be used by an adversary to launch dictionary and/or brute force attacks (MITRE ATTACK T1201).

Reference: MITRE ATTACK T1201

Remediation: Implement a strong password policy that enforces complex passwords and limits password reuse.

The policy also allows for weak or reused passwords, missing multi-factor authentication, session-management flaws, or poor credential-recovery flows, which can lead to an attacker impersonating a legitimate user or taking over a session (OWASP Top 10 A07:2025).

Reference: OWASP Top 10 A07:2025

Remediation: Implement a strong password policy that enforces complex passwords, limits password reuse, and requires multi-factor authentication.

The policy also does not direct security activities for outsourced software development and the resulting artifacts, which is a requirement for secure development (ISO 27001 A.8.30).

Reference: ISO 27001 A.8.30

Remediation: Implement a secure development policy that directs security activities for outsourced software development and the resulting artifacts.

In summary, the IAM policy has several security issues that need to be addressed, including overly permissive policies, allowing access to sensitive resources, and not implementing a least-privilege approach. Remediation steps have been provided to address these issues.
