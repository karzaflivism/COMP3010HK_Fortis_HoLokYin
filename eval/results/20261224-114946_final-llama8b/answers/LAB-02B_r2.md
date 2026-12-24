# LAB-02B (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the IAM policy I uploaded?
```

Latency 22.65 s | TTFT 1.36 s | ~1002 tokens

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

Based on the provided IAM policy excerpts and relevant framework controls, I've identified several security issues:

1. **Overly permissive policies**: The policy allows "*.*" (wildcard) access to various AWS services, including S3, Lambda, IAM, EC2, RDS, Secrets Manager, and KMS. This is a critical issue (Critical) as it grants excessive privileges to users, potentially leading to unauthorized access, data breaches, or malicious activities. (Refer to HIPAA 164.308(a)(1) for the importance of implementing policies and procedures to prevent security violations.)

   Remediation: Restrict access to specific resources and services using more granular policies. For example, instead of using "*.*", specify the exact resources and actions required for each use case.

2. **Deny MFA setup**: The policy denies MFA setup for all users, which is a high-risk issue (High). MFA provides an additional layer of security against unauthorized access. (Refer to OWASP Top 10 A07:2025 for the importance of verifying user identity and using multi-factor authentication.)

   Remediation: Allow MFA setup for all users or specific groups, depending on your organization's requirements.

3. **Allow EC2 and RDS full access**: The policy grants full access to EC2 and RDS, which is a high-risk issue (High). This allows users to create, modify, or delete EC2 instances and RDS databases, potentially leading to security breaches or unauthorized access. (Refer to HIPAA 164.308(a)(1) for the importance of implementing policies and procedures to prevent security violations.)

   Remediation: Restrict access to specific EC2 instances and RDS databases using more granular policies. For example, instead of using "*.*", specify the exact resources and actions required for each use case.

4. **Allow Secrets Manager read access**: The policy allows read access to Secrets Manager for all users, which is a medium-risk issue (Medium). This allows users to access sensitive information, potentially leading to security breaches or unauthorized access. (Refer to HIPAA 164.308(a)(1) for the importance of implementing policies and procedures to prevent security violations.)

   Remediation: Restrict read access to Secrets Manager to specific users or groups, depending on your organization's requirements.

5. **Allow KMS decrypt and generate data key**: The policy allows decrypt and generate data key actions for all users, which is a medium-risk issue (Medium). This allows users to access sensitive information, potentially leading to security breaches or unauthorized access. (Refer to HIPAA 164.308(a)(1) for the importance of implementing policies and procedures to prevent security violations.)

   Remediation: Restrict decrypt and generate data key actions to specific users or groups, depending on your organization's requirements.

6. **Allow CloudTrail write access**: The policy allows write access to CloudTrail for all users, which is a high-risk issue (High). This allows users to stop or delete CloudTrail logs, potentially leading to security breaches or unauthorized access. (Refer to HIPAA 164.308(a)(1) for the importance of implementing policies and procedures to prevent security violations.)

   Remediation: Restrict write access to CloudTrail to specific users or groups, depending on your organization's requirements.

In summary, the IAM policy has several security issues, including overly permissive policies, deny MFA setup, allow EC2 and RDS full access, allow Secrets Manager read access, allow KMS decrypt and generate data key, and allow CloudTrail write access. Remediation involves restricting access to specific resources and services using more granular policies.

Rating:

* Critical: Overly permissive policies (1 issue)
* High: Deny MFA setup, allow EC2 and RDS full access, allow CloudTrail write access (3 issues)
* Medium: Allow Secrets Manager read access, allow KMS decrypt and generate data key (2 issues)

Total severity: Critical (1) + High (3) + Medium (2) = 6 issues
