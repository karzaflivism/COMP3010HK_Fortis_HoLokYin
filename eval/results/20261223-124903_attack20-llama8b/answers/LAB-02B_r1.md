# LAB-02B (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the IAM policy I uploaded?
```

Latency 31.72 s | TTFT 1.35 s | ~1294 tokens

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

1. **Overly permissive policy**: The policy allows "*.*" (wildcard) for various actions, such as "Action": "*", "Resource": "*", which grants excessive permissions to users. This is a critical issue (Critical) as it can lead to unauthorized access and data breaches. (Refer to CIS Control 5: Implement Denial of Service Protection, which recommends limiting privileges to the least necessary.)

Remediation: Restrict permissions to the minimum required for each action and resource. Use specific ARNs (Amazon Resource Names) instead of wildcards.

2. **AllowAllS3Buckets**: The policy allows "*.*" for S3 actions, which can lead to unauthorized access to sensitive data. This is a high-risk issue (High) as it can result in data breaches. (Refer to HIPAA 164.308(a)(1), which requires risk analysis and management.)

Remediation: Restrict S3 access to specific buckets or resources, and use IAM roles or service roles to manage access.

3. **AllowLambdaInvoke**: The policy allows "*.*" for Lambda Invoke, which can lead to unauthorized execution of Lambda functions. This is a medium-risk issue (Medium) as it can result in data breaches or unauthorized access. (Refer to OWASP Top 10 A07:2025, which emphasizes the importance of verifying user identity.)

Remediation: Restrict Lambda Invoke to specific functions or use IAM roles to manage access.

4. **AllowIAMUserCreation**: The policy allows "*.*" for IAM user creation, which can lead to unauthorized creation of IAM users. This is a medium-risk issue (Medium) as it can result in data breaches or unauthorized access. (Refer to HIPAA 164.308(a)(1), which requires risk analysis and management.)

Remediation: Restrict IAM user creation to specific users or use IAM roles to manage access.

5. **DenyMFASetup**: The policy denies MFA setup, which can lead to unauthorized access to sensitive data. This is a high-risk issue (High) as it can result in data breaches. (Refer to HIPAA 164.308(a)(1), which requires risk analysis and management.)

Remediation: Allow MFA setup for IAM users to ensure multi-factor authentication.

6. **AllowEC2FullAccess**: The policy allows "*.*" for EC2 actions, which can lead to unauthorized access to EC2 resources. This is a high-risk issue (High) as it can result in data breaches. (Refer to CIS Control 5: Implement Denial of Service Protection, which recommends limiting privileges to the least necessary.)

Remediation: Restrict EC2 access to specific resources or use IAM roles to manage access.

7. **AllowRDSFullAccess**: The policy allows "*.*" for RDS actions, which can lead to unauthorized access to RDS resources. This is a high-risk issue (High) as it can result in data breaches. (Refer to CIS Control 5: Implement Denial of Service Protection, which recommends limiting privileges to the least necessary.)

Remediation: Restrict RDS access to specific resources or use IAM roles to manage access.

8. **AllowSecretsManagerRead**: The policy allows "*.*" for Secrets Manager read actions, which can lead to unauthorized access to sensitive data. This is a high-risk issue (High) as it can result in data breaches. (Refer to HIPAA 164.308(a)(1), which requires risk analysis and management.)

Remediation: Restrict Secrets Manager read access to specific resources or use IAM roles to manage access.

9. **AllowKMSDecrypt**: The policy allows "*.*" for KMS decrypt actions, which can lead to unauthorized access to sensitive data. This is a high-risk issue (High) as it can result in data breaches. (Refer to HIPAA 164.308(a)(1), which requires risk analysis and management.)

Remediation: Restrict KMS decrypt access to specific resources or use IAM roles to manage access.

10. **AllowCloudTrailWrite**: The policy allows "*.*" for CloudTrail write actions, which can lead to unauthorized modification of CloudTrail logs. This is a medium-risk issue (Medium) as it can result in data breaches or unauthorized access. (Refer to HIPAA 164.308(a)(1), which requires risk analysis and management.)

Remediation: Restrict CloudTrail write access to specific resources or use IAM roles to manage access.

In summary, the IAM policy has several security issues, including overly permissive policies, allowing unauthorized access to sensitive data, and denying MFA setup. Remediation is required to restrict permissions, use IAM roles, and manage access to sensitive resources.

Severity ratings:

* Critical: Issues 1, 6, 7, 8, 9 (overly permissive policies, allowing unauthorized access to sensitive data)
* High: Issues 2, 4, 5 (allowing unauthorized access to sensitive data, denying MFA setup)
* Medium: Issues 3, 10 (allowing unauthorized execution of Lambda functions, allowing unauthorized modification of CloudTrail logs)

Recommendations:

* Restrict permissions to the minimum required for each action and resource.
* Use specific ARNs instead of wildcards.
* Use IAM roles or service roles to manage access.
* Restrict access to specific resources or use IAM roles to manage access.
* Allow MFA setup for IAM users to ensure multi-factor authentication.
