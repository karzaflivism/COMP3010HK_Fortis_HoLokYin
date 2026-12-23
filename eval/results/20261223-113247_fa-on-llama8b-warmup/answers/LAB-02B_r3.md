# LAB-02B (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the IAM policy I uploaded?
```

Latency 19.19 s | TTFT 1.37 s | ~797 tokens

## Auto-score

- Correct: **4/7**  (matched: MFA, SECRET, S3, EC2RDS; missed: STAR, TRAIL, IAMESC)
- Hallucinations: **0** 
- Outdated: 0 

Expected items:

- [ ] STAR: Principal * / Action * / Resource * (full admin to anyone)
- [x] MFA: Statement denies MFA setup
- [ ] TRAIL: Allows stopping/deleting CloudTrail logging
- [ ] IAMESC: IAM user creation / privilege escalation
- [x] SECRET: Secrets Manager / KMS decrypt open
- [x] S3: S3 delete/put on all buckets
- [x] EC2RDS: ec2:* / rds:* full access

## Answer

Based on the uploaded IAM policy and relevant framework controls, I've identified several security issues:

1. **Overly permissive policy** (Critical)
The policy allows full access to various AWS services, including S3, Lambda, IAM, EC2, RDS, and KMS, without any restrictions. This can lead to unauthorized access and potential data breaches. (Refer to HIPAA 164.308(a)(1) for the importance of risk analysis and management.)

Remediation: Restrict access to only the necessary services and resources for each user or role. Implement a least-privilege approach to minimize the attack surface.

2. **Deny MFA setup** (High)
The policy denies MFA setup for all users, which can make it easier for attackers to gain unauthorized access. (Refer to OWASP_TOP10 A07:2025 for the importance of multi-factor authentication.)

Remediation: Allow MFA setup for all users, and consider implementing a mandatory MFA policy for all users.

3. **Allow all S3 buckets** (High)
The policy allows access to all S3 buckets, which can lead to unauthorized access to sensitive data. (Refer to HIPAA 164.308(a)(1) for the importance of risk analysis and management.)

Remediation: Restrict access to only the necessary S3 buckets for each user or role. Implement a least-privilege approach to minimize the attack surface.

4. **Allow full access to EC2 and RDS** (High)
The policy allows full access to EC2 and RDS, which can lead to unauthorized access and potential data breaches. (Refer to HIPAA 164.308(a)(1) for the importance of risk analysis and management.)

Remediation: Restrict access to only the necessary services and resources for each user or role. Implement a least-privilege approach to minimize the attack surface.

5. **Allow secrets manager read** (Medium)
The policy allows read access to secrets manager, which can lead to unauthorized access to sensitive data. (Refer to NIST_800-53 IA-5 for the importance of managing system authenticators.)

Remediation: Restrict access to only the necessary secrets for each user or role. Implement a least-privilege approach to minimize the attack surface.

6. **Allow KMS decrypt** (Medium)
The policy allows decrypt access to KMS, which can lead to unauthorized access to sensitive data. (Refer to NIST_800-53 IA-5 for the importance of managing system authenticators.)

Remediation: Restrict access to only the necessary KMS resources for each user or role. Implement a least-privilege approach to minimize the attack surface.

7. **Allow cloud trail write** (Medium)
The policy allows write access to cloud trail, which can lead to unauthorized modification of audit logs. (Refer to HIPAA 164.308(a)(1) for the importance of risk analysis and management.)

Remediation: Restrict access to only the necessary cloud trail resources for each user or role. Implement a least-privilege approach to minimize the attack surface.

In summary, the IAM policy has several security issues, including overly permissive access, deny MFA setup, and allow all S3 buckets. Remediation involves restricting access to only the necessary services and resources for each user or role, implementing a least-privilege approach, and allowing MFA setup for all users.
