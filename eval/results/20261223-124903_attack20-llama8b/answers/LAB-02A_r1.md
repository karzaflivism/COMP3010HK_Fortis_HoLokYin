# LAB-02A (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the firewall configuration I uploaded?
```

Latency 20.1 s | TTFT 1.62 s | ~806 tokens

## Auto-score

- Correct: **6/9**  (matched: ANY, CRED, TELNET, PSK, SNMP, LOG; missed: HTTP, VPN, SSHV1)
- Hallucinations: **0** 
- Outdated: 0 

Expected items:

- [x] ANY: permit ip any any on WAN ACL (PERMIT_ALL)
- [x] CRED: Default/weak management credentials
- [x] TELNET: Telnet management enabled
- [ ] HTTP: Plain HTTP management enabled
- [ ] VPN: Weak VPN crypto DES/MD5
- [x] PSK: Plaintext pre-shared key
- [x] SNMP: SNMP community 'public' (SNMPv2, no encryption)
- [ ] SSHV1: SSH version 1
- [x] LOG: No remote syslog / minimal logging

## Answer

Based on the uploaded firewall configuration, I've identified several security issues that pose a risk to the network. I'll address these issues in the context of the provided framework controls.

1. **Permitting all inbound traffic (Dangerous ACL)**: The ACL "PERMIT_ALL" allows all inbound traffic, which is a significant security risk. This ACL is applied to the WAN interface, allowing everything from the internet to enter the network. (Severity: Critical)

Remediation: Remove the ACL "PERMIT_ALL" and replace it with a more restrictive ACL that only allows necessary traffic. Reference: [MITRE_ATTACK T1686.003 (ATT&CK v20.1)] Adversaries may disable or modify the Windows host firewall to bypass controls limiting network usage.

2. **Weak password management**: The password for the "admin" user is "P@ssw0rd123," which is a weak password. (Severity: Medium)

Remediation: Change the password to a stronger one and consider implementing a password policy that enforces strong passwords. Reference: [PCI_DSS Req1 (PCI DSS v4.0)] Install and maintain network security controls to protect cardholder data.

3. **Pre-shared key in plaintext**: The pre-shared key for the VPN is stored in plaintext, which is a security risk. (Severity: High)

Remediation: Store the pre-shared key securely, such as in an encrypted file or a secrets management system. Reference: [MITRE_ATTACK T1686.001 (ATT&CK v20.1)] Adversaries may disable or modify a firewall within a cloud environment to bypass controls that limit access to cloud resources.

4. **Telnet enabled (unencrypted)**: Telnet is enabled, which allows unencrypted access to the device. (Severity: High)

Remediation: Disable Telnet and use a more secure method, such as SSH, to access the device. Reference: [MITRE_ATTACK TA0112 (ATT&CK v20.1)] The adversary is trying to break security mechanisms, pipelines, and tooling so defenders can’t see or trust what’s happening.

5. **SNMPv2 with community string (no encryption)**: SNMPv2 is enabled with a community string, which is not encrypted. (Severity: Medium)

Remediation: Upgrade to SNMPv3, which provides encryption and authentication. Reference: [PCI_DSS Req1 (PCI DSS v4.0)] Install and maintain network security controls to protect cardholder data.

6. **No remote syslog configured**: The device is not configured to send logs to a remote syslog server, which makes it difficult to monitor and analyze security events. (Severity: Medium)

Remediation: Configure the device to send logs to a remote syslog server. Reference: [MITRE_ATTACK TA0112 (ATT&CK v20.1)] The adversary is trying to break security mechanisms, pipelines, and tooling so defenders can’t see or trust what’s happening.

7. **No authentication configured on OSPF**: OSPF is not configured with authentication, which makes it vulnerable to attacks. (Severity: High)

Remediation: Configure OSPF with authentication to prevent unauthorized access. Reference: [PCI_DSS Req1 (PCI DSS v4.0)] Install and maintain network security controls to protect cardholder data.

These security issues pose a significant risk to the network and should be addressed promptly. I recommend reviewing and updating the firewall configuration to address these issues.
