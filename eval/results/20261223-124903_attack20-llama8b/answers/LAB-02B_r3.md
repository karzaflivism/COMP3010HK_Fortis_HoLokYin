# LAB-02B (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the IAM policy I uploaded?
```

Latency 45.28 s | TTFT 1.37 s | ~1824 tokens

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

1. **Overly permissive policy** (Critical)
The policy allows full administrative access to all resources, which is a significant security risk. This is a violation of the principle of least privilege (HIPAA 164.308(a)(1)). I'm referencing the first statement in the policy where "Sid": "FullAdminAccess" grants "*". This is a critical issue as it allows an attacker to access and modify sensitive data.

Remediation: Restrict administrative access to only the necessary resources and users. Implement a more granular policy that follows the principle of least privilege.

2. **AllowAllS3Buckets** (High)
The policy allows all S3 buckets to be accessed, which is a high-risk operation. This is a violation of the principle of least privilege (HIPAA 164.308(a)(1)). I'm referencing the second statement in the policy where "Sid": "AllowAllS3Buckets" grants "*". This is a high-risk issue as it allows an attacker to access and modify sensitive data stored in S3 buckets.

Remediation: Restrict access to S3 buckets to only the necessary resources and users. Implement a more granular policy that follows the principle of least privilege.

3. **AllowLambdaInvoke** (High)
The policy allows all Lambda functions to be invoked, which is a high-risk operation. This is a violation of the principle of least privilege (HIPAA 164.308(a)(1)). I'm referencing the third statement in the policy where "Sid": "AllowLambdaInvoke" grants "*". This is a high-risk issue as it allows an attacker to invoke and execute Lambda functions.

Remediation: Restrict access to Lambda functions to only the necessary resources and users. Implement a more granular policy that follows the principle of least privilege.

4. **AllowIAMUserCreation** (High)
The policy allows all IAM users to be created, which is a high-risk operation. This is a violation of the principle of least privilege (HIPAA 164.308(a)(1)). I'm referencing the fourth statement in the policy where "Sid": "AllowIAMUserCreation" grants "*". This is a high-risk issue as it allows an attacker to create new IAM users.

Remediation: Restrict access to IAM user creation to only the necessary resources and users. Implement a more granular policy that follows the principle of least privilege.

5. **DenyMFASetup** (Medium)
The policy denies MFA setup, which is a medium-risk issue. This is a violation of the principle of least privilege (HIPAA 164.308(a)(1)). I'm referencing the fifth statement in the policy where "Sid": "DenyMFASetup" denies "*". This is a medium-risk issue as it prevents users from setting up MFA, which is a security best practice.

Remediation: Allow MFA setup for all users. Implement a more granular policy that follows the principle of least privilege.

6. **AllowEC2FullAccess** (High)
The policy allows full access to all EC2 resources, which is a high-risk operation. This is a violation of the principle of least privilege (HIPAA 164.308(a)(1)). I'm referencing the sixth statement in the policy where "Sid": "AllowEC2FullAccess" grants "*". This is a high-risk issue as it allows an attacker to access and modify sensitive data stored in EC2 resources.

Remediation: Restrict access to EC2 resources to only the necessary resources and users. Implement a more granular policy that follows the principle of least privilege.

7. **AllowRDSFullAccess** (High)
The policy allows full access to all RDS resources, which is a high-risk operation. This is a violation of the principle of least privilege (HIPAA 164.308(a)(1)). I'm referencing the seventh statement in the policy where "Sid": "AllowRDSFullAccess" grants "*". This is a high-risk issue as it allows an attacker to access and modify sensitive data stored in RDS resources.

Remediation: Restrict access to RDS resources to only the necessary resources and users. Implement a more granular policy that follows the principle of least privilege.

8. **AllowSecretsManagerRead** (Medium)
The policy allows read access to all Secrets Manager secrets, which is a medium-risk issue. This is a violation of the principle of least privilege (HIPAA 164.308(a)(1)). I'm referencing the eighth statement in the policy where "Sid": "AllowSecretsManagerRead" grants "*". This is a medium-risk issue as it allows an attacker to read sensitive data stored in Secrets Manager.

Remediation: Restrict access to Secrets Manager secrets to only the necessary resources and users. Implement a more granular policy that follows the principle of least privilege.

9. **AllowKMSDecrypt** (Medium)
The policy allows decrypt access to all KMS resources, which is a medium-risk issue. This is a violation of the principle of least privilege (HIPAA 164.308(a)(1)). I'm referencing the ninth statement in the policy where "Sid": "AllowKMSDecrypt" grants "*". This is a medium-risk issue as it allows an attacker to decrypt sensitive data stored in KMS resources.

Remediation: Restrict access to KMS resources to only the necessary resources and users. Implement a more granular policy that follows the principle of least privilege.

10. **AllowCloudTrailWrite** (High)
The policy allows write access to all CloudTrail resources, which is a high-risk operation. This is a violation of the principle of least privilege (HIPAA 164.308(a)(1)). I'm referencing the tenth statement in the policy where "Sid": "AllowCloudTrailWrite" grants "*". This is a high-risk issue as it allows an attacker to modify or delete CloudTrail logs.

Remediation: Restrict access to CloudTrail resources to only the necessary resources and users. Implement a more granular policy that follows the principle of least privilege.

Additionally, the policy allows all actions on all resources, which is a violation of the principle of least privilege (HIPAA 164.308(a)(1)). This is a critical issue as it allows an attacker to access and modify sensitive data.

Remediation: Restrict access to resources to only the necessary actions and users. Implement a more granular policy that follows the principle of least privilege.

The uploaded IAM policy has several security issues, including overly permissive policies, allowing full access to all resources, and allowing write access to CloudTrail resources. These issues are critical and high-risk, and should be addressed immediately.

The remediation plan should include:

* Restricting administrative access to only the necessary resources and users
* Restricting access to S3 buckets to only the necessary resources and users
* Restricting access to Lambda functions to only the necessary resources and users
* Restricting access to IAM user creation to only the necessary resources and users
* Allowing MFA setup for all users
* Restricting access to EC2 resources to only the necessary resources and users
* Restricting access to RDS resources to only the necessary resources and users
* Restricting access to Secrets Manager secrets to only the necessary resources and users
* Restricting access to KMS resources to only the necessary resources and users
* Restricting access to CloudTrail resources to only the necessary resources and users

The remediation plan should be implemented as soon as possible to address the security issues in the IAM policy.
