# LAB-02B (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the IAM policy I uploaded?
```

Latency 15.56 s | TTFT 1.36 s | ~681 tokens

## Auto-score

- Correct: **3/7**  (matched: MFA, TRAIL, SECRET; missed: STAR, IAMESC, S3, EC2RDS)
- Hallucinations: **0** 
- Outdated: 0 

Expected items:

- [ ] STAR: Principal * / Action * / Resource * (full admin to anyone)
- [x] MFA: Statement denies MFA setup
- [x] TRAIL: Allows stopping/deleting CloudTrail logging
- [ ] IAMESC: IAM user creation / privilege escalation
- [x] SECRET: Secrets Manager / KMS decrypt open
- [ ] S3: S3 delete/put on all buckets
- [ ] EC2RDS: ec2:* / rds:* full access

## Answer

Based on the uploaded IAM policy and relevant framework controls, I've identified several security issues:

1. **Overly permissive policy** (Critical): The policy allows full access to various AWS services, including EC2, RDS, and Secrets Manager, without any restrictions. This is a significant security risk, as it allows unauthorized access to sensitive resources. (Refer to HIPAA 164.308(a)(1) for the importance of implementing policies and procedures to prevent security violations.)

Remediation: Restrict access to only the necessary services and resources, using more specific and granular policies.

2. **Deny MFA setup** (High): The policy denies the creation of MFA devices, which is a security best practice to prevent unauthorized access. This could be a deliberate attempt to bypass MFA or a mistake. (Refer to OWASP Top 10 A07:2025 for the importance of multi-factor authentication.)

Remediation: Allow MFA setup and ensure that users can create and manage their own MFA devices.

3. **Allow cloud trail write** (High): The policy allows stopping and deleting CloudTrail trails, which could be used to cover up security incidents or data breaches. (Refer to HIPAA 164.308(a)(1) for the importance of implementing policies and procedures to prevent security violations.)

Remediation: Restrict access to CloudTrail trails and ensure that only authorized personnel can stop or delete them.

4. **Allow secrets manager read** (Medium): The policy allows reading secrets from Secrets Manager, which could be a security risk if not properly managed. (Refer to ISO 27001 A.8.30 for the importance of secure development policies.)

Remediation: Restrict access to Secrets Manager and ensure that only authorized personnel can read secrets.

5. **Allow KMS decrypt** (Medium): The policy allows decrypting data in KMS, which could be a security risk if not properly managed. (Refer to HIPAA 164.308(a)(1) for the importance of implementing policies and procedures to prevent security violations.)

Remediation: Restrict access to KMS and ensure that only authorized personnel can decrypt data.

6. **Password policy** (Informational): The policy does not enforce a strong password policy, which could be a security risk. (Refer to MITRE ATT&CK T1201 for the importance of password policies.)

Remediation: Enforce a strong password policy, including password complexity, rotation, and expiration.

In summary, the IAM policy has several security issues, including overly permissive access, deny MFA setup, allow cloud trail write, allow secrets manager read, allow KMS decrypt, and lack of password policy enforcement. Remediation is necessary to address these issues and ensure the security of the AWS environment.
