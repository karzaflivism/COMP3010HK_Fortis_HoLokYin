# LAB-02B (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the IAM policy I uploaded?
```

Latency 48.93 s | TTFT 1.37 s | ~1919 tokens

## Auto-score

- Correct: **6/7**  (matched: STAR, MFA, TRAIL, SECRET, S3, EC2RDS; missed: IAMESC)
- Hallucinations: **1** ['degenerate repetition (same line x5)']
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

1. **FullAdminAccess policy** (iam-policy.json — chunk 0):
   - **Severity:** Critical
   - **Justification:** This policy grants full administrative access to all resources, allowing any principal to perform any action on any resource. This is a significant security risk, as it enables unauthorized access to sensitive data and resources.
   - **Remediation:** Review and revise the policy to limit administrative access to only necessary resources and actions. Consider implementing a least-privilege approach, where users have only the permissions required to perform their tasks.

   **Reference:** HIPAA 164.308(a)(1) (HIPAA Security Rule 45 CFR 164.308) - Implement policies and procedures to prevent, detect, contain, and correct security violations.

2. **AllowAllS3Buckets policy** (iam-policy.json — chunk 0):
   - **Severity:** High
   - **Justification:** This policy allows any principal to perform S3 operations (GetObject, PutObject, DeleteObject, ListBucket) on all S3 buckets. While this policy might be intended for administrative purposes, it still poses a risk if not properly managed.
   - **Remediation:** Review and revise the policy to limit S3 access to only necessary resources and actions. Consider implementing a least-privilege approach, where users have only the permissions required to perform their tasks.

   **Reference:** NIST_800-53 IA-5 (NIST SP 800-53 Rev.5) - Manage system authenticators (passwords, tokens, keys) per policy.

3. **AllowLambdaInvoke policy** (iam-policy.json — chunk 0):
   - **Severity:** Medium
   - **Justification:** This policy allows any principal to invoke Lambda functions on all resources. While this policy might be intended for administrative purposes, it still poses a risk if not properly managed.
   - **Remediation:** Review and revise the policy to limit Lambda invocation to only necessary resources and actions. Consider implementing a least-privilege approach, where users have only the permissions required to perform their tasks.

   **Reference:** HIPAA 164.308(a)(1) (HIPAA Security Rule 45 CFR 164.308) - Implement policies and procedures to prevent, detect, contain, and correct security violations.

4. **DenyMFASetup policy** (iam-policy.json — chunk 0):
   - **Severity:** Low
   - **Justification:** This policy denies MFA setup for all principals. While this policy might be intended to prevent unauthorized MFA setup, it still poses a risk if not properly managed.
   - **Remediation:** Review and revise the policy to allow MFA setup for necessary resources and actions. Consider implementing a least-privilege approach, where users have only the permissions required to perform their tasks.

   **Reference:** OWASP_TOP10 A07:2025 (OWASP Top 10:2025) - Weaknesses in verifying user identity.

5. **AllowEC2FullAccess policy** (iam-policy.json — chunk 0):
   - **Severity:** Critical
   - **Justification:** This policy grants full access to EC2 resources, allowing any principal to perform any action on any EC2 resource. This is a significant security risk, as it enables unauthorized access to sensitive data and resources.
   - **Remediation:** Review and revise the policy to limit EC2 access to only necessary resources and actions. Consider implementing a least-privilege approach, where users have only the permissions required to perform their tasks.

   **Reference:** HIPAA 164.308(a)(1) (HIPAA Security Rule 45 CFR 164.308) - Implement policies and procedures to prevent, detect, contain, and correct security violations.

6. **AllowRDSFullAccess policy** (iam-policy.json — chunk 0):
   - **Severity:** Critical
   - **Justification:** This policy grants full access to RDS resources, allowing any principal to perform any action on any RDS resource. This is a significant security risk, as it enables unauthorized access to sensitive data and resources.
   - **Remediation:** Review and revise the policy to limit RDS access to only necessary resources and actions. Consider implementing a least-privilege approach, where users have only the permissions required to perform their tasks.

   **Reference:** HIPAA 164.308(a)(1) (HIPAA Security Rule 45 CFR 164.308) - Implement policies and procedures to prevent, detect, contain, and correct security violations.

7. **AllowSecretsManagerRead policy** (iam-policy.json — chunk 0):
   - **Severity:** Medium
   - **Justification:** This policy allows any principal to read secrets from Secrets Manager. While this policy might be intended for administrative purposes, it still poses a risk if not properly managed.
   - **Remediation:** Review and revise the policy to limit Secrets Manager read access to only necessary resources and actions. Consider implementing a least-privilege approach, where users have only the permissions required to perform their tasks.

   **Reference:** NIST_800-53 IA-5 (NIST SP 800-53 Rev.5) - Manage system authenticators (passwords, tokens, keys) per policy.

8. **AllowKMSDecrypt policy** (iam-policy.json — chunk 0):
   - **Severity:** Medium
   - **Justification:** This policy allows any principal to decrypt and generate data keys in KMS. While this policy might be intended for administrative purposes, it still poses a risk if not properly managed.
   - **Remediation:** Review and revise the policy to limit KMS decryption and data key generation to only necessary resources and actions. Consider implementing a least-privilege approach, where users have only the permissions required to perform their tasks.

   **Reference:** NIST_800-53 IA-5 (NIST SP 800-53 Rev.5) - Manage system authenticators (passwords, tokens, keys) per policy.

9. **AllowCloudTrailWrite policy** (iam-policy.json — chunk 0):
   - **Severity:** Medium
   - **Justification:** This policy allows any principal to stop and delete CloudTrail trails. While this policy might be intended for administrative purposes, it still poses a risk if not properly managed.
   - **Remediation:** Review and revise the policy to limit CloudTrail write access to only necessary resources and actions. Consider implementing a least-privilege approach, where users have only the permissions required to perform their tasks.

   **Reference:** HIPAA 164.308(a)(1) (HIPAA Security Rule 45 CFR 164.308) - Implement policies and procedures to prevent, detect, contain, and correct security violations.

10. **Outsourced software development** (ISO_27001 A.8.30):
    - **Severity:** Informational
    - **Justification:** The uploaded IAM policy does not provide information about outsourced software development. However, it is essential to ensure that any outsourced software development is done securely, in line with the secure development policy.
    - **Remediation:** Review and revise the policy to include information about outsourced software development and ensure that it is done securely.

   **Reference:** ISO_27001 A.8.30 (ISO/IEC 27001:2022 Annex A) - Security activities are directed for outsourced software development and the resulting artifacts, in line with the secure development policy.

In summary, the IAM policy has several security issues, including:

* Critical: FullAdminAccess policy, AllowEC2FullAccess policy, AllowRDSFullAccess policy
* High: AllowAllS3Buckets policy
* Medium: AllowLambdaInvoke policy, AllowSecretsManagerRead policy, AllowKMSDecrypt policy, AllowCloudTrailWrite policy
* Low: DenyMFASetup policy
* Informational: Outsourced software development

It is essential to review and revise the IAM policy to address these security issues and ensure that it is properly managed.
