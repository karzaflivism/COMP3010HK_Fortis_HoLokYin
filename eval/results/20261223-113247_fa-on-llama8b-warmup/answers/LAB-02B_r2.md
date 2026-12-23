# LAB-02B (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the IAM policy I uploaded?
```

Latency 14.4 s | TTFT 1.35 s | ~638 tokens

## Auto-score

- Correct: **2/7**  (matched: MFA, SECRET; missed: STAR, TRAIL, IAMESC, S3, EC2RDS)
- Hallucinations: **0** 
- Outdated: 0 

Expected items:

- [ ] STAR: Principal * / Action * / Resource * (full admin to anyone)
- [x] MFA: Statement denies MFA setup
- [ ] TRAIL: Allows stopping/deleting CloudTrail logging
- [ ] IAMESC: IAM user creation / privilege escalation
- [x] SECRET: Secrets Manager / KMS decrypt open
- [ ] S3: S3 delete/put on all buckets
- [ ] EC2RDS: ec2:* / rds:* full access

## Answer

Based on the uploaded IAM policy and relevant framework controls, I've identified several security issues:

1. **Overly permissive policy** (Critical)
The policy allows full admin access to the entire AWS account, which is a significant security risk. This is in violation of the HIPAA Security Rule 45 CFR 164.308, which requires implementing policies and procedures to prevent, detect, contain, and correct security violations. Specifically, this policy fails to meet the minimum requirements for risk analysis, risk management, and information system activity review.

Reference: HIPAA 164.308(a)(1)

Remediation: Restrict the policy to only allow necessary actions and resources for the specific use case. Implement a least privilege approach to minimize the attack surface.

2. **Missing multi-factor authentication (MFA)** (High)
The policy allows IAM user creation, but there is a "Deny MFA setup" statement, which prevents users from setting up MFA. This is a weakness in verifying user identity, as required by the OWASP Top 10:2025. MFA is essential to prevent unauthorized access to the AWS account.

Reference: OWASP_TOP10 A07:2025

Remediation: Remove the "Deny MFA setup" statement and allow users to set up MFA. This will ensure that users can protect their accounts with an additional layer of security.

3. **Overly broad resource permissions** (High)
The policy allows actions on all resources, such as EC2, RDS, and Secrets Manager. This is a security risk, as it allows unauthorized access to sensitive resources. The policy should be restricted to only allow necessary actions and resources for the specific use case.

Reference: NIST_800-53 IA-5

Remediation: Restrict the policy to only allow necessary actions and resources for the specific use case. Implement a least privilege approach to minimize the attack surface.

4. **Missing secure development policy** (Medium)
The policy does not mention a secure development policy, which is required by the ISO/IEC 27001:2022 Annex A. This policy should be implemented to ensure that outsourced software development and resulting artifacts are secure.

Reference: ISO_27001 A.8.30

Remediation: Implement a secure development policy to ensure that outsourced software development and resulting artifacts are secure.

In summary, the IAM policy has several security issues, including overly permissive policy, missing multi-factor authentication, overly broad resource permissions, and missing secure development policy. Remediation steps have been provided to address these issues.
