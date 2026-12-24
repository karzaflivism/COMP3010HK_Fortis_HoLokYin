# LAB-02A (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the firewall configuration I uploaded?
```

Latency 22.64 s | TTFT 1.63 s | ~904 tokens

## Auto-score

- Correct: **6/9**  (matched: ANY, CRED, TELNET, SNMP, SSHV1, LOG; missed: HTTP, VPN, PSK)
- Hallucinations: **0** 
- Outdated: 0 

Expected items:

- [x] ANY: permit ip any any on WAN ACL (PERMIT_ALL)
- [x] CRED: Default/weak management credentials
- [x] TELNET: Telnet management enabled
- [ ] HTTP: Plain HTTP management enabled
- [ ] VPN: Weak VPN crypto DES/MD5
- [ ] PSK: Plaintext pre-shared key
- [x] SNMP: SNMP community 'public' (SNMPv2, no encryption)
- [x] SSHV1: SSH version 1
- [x] LOG: No remote syslog / minimal logging

## Answer

Based on the uploaded firewall configuration, I've identified several security issues that pose a risk to the network. I'll address each issue, referencing relevant framework controls and providing concrete remediation.

1. **Permitting all inbound traffic (Dangerous ACL)**:
   - Severity: Critical
   - Issue: The ACL "PERMIT_ALL" allows all inbound traffic, which is a significant security risk. This ACL is applied to the WAN interface, allowing everything from the internet to enter the network.
   - Remediation: Remove the ACL "PERMIT_ALL" and replace it with a more restrictive ACL that only allows necessary traffic. Reference: [MITRE_ATTACK T1686.003 (ATT&CK v20.1)] Adversaries may disable or modify the Windows host firewall to bypass controls limiting network usage.

2. **Weak Passwords**:
   - Severity: High
   - Issue: The passwords "admin123" and "P@ssw0rd123" are weak and easily guessable. This poses a significant risk if an attacker gains access to the system.
   - Remediation: Change all passwords to strong, unique values that meet the organization's password policy. Reference: [PCI_DSS Req1 (PCI DSS v4.0)] Install and maintain network security controls to protect cardholder data.

3. **Telnet Enabled (Unencrypted)**:
   - Severity: High
   - Issue: Telnet is enabled, allowing unencrypted remote access to the device. This is a significant security risk, as an attacker can intercept sensitive information.
   - Remediation: Disable Telnet and use a more secure protocol like SSH. Reference: [MITRE_ATTACK TA0112 (ATT&CK v20.1)] The adversary is trying to break security mechanisms, pipelines, and tooling so defenders can’t see or trust what’s happening.

4. **Weak SSH Configuration**:
   - Severity: High
   - Issue: The SSH configuration uses weak crypto (version 1) and has a short timeout (120 seconds). This poses a significant risk, as an attacker can exploit these weaknesses.
   - Remediation: Upgrade to SSH version 2 and increase the timeout to a more secure value. Reference: [MITRE_ATTACK T1686.001 (ATT&CK v20.1)] Adversaries may disable or modify a firewall within a cloud environment to bypass controls that limit access to cloud resources.

5. **Minimal Logging**:
   - Severity: Medium
   - Issue: The logging configuration is minimal, with no remote syslog configured. This makes it difficult to monitor and respond to security incidents.
   - Remediation: Configure remote syslog to a secure location and increase the logging level to provide more detailed information. Reference: [PCI_DSS Req1 (PCI DSS v4.0)] Install and maintain network security controls to protect cardholder data.

6. **SNMPv2 with Community String**:
   - Severity: Medium
   - Issue: SNMPv2 is enabled with a community string, which is not encrypted. This poses a risk, as an attacker can intercept sensitive information.
   - Remediation: Disable SNMPv2 and enable a more secure protocol like SNMPv3 with encryption. Reference: [MITRE_ATTACK T1686.003 (ATT&CK v20.1)] Adversaries may disable or modify the Windows host firewall to bypass controls limiting network usage.

7. **No Authentication on OSPF**:
   - Severity: Medium
   - Issue: OSPF is configured without authentication, which poses a risk to the network's integrity.
   - Remediation: Configure OSPF with authentication to ensure the integrity of the routing protocol. Reference: [PCI_DSS Req1 (PCI DSS v4.0)] Install and maintain network security controls to protect cardholder data.

These security issues pose significant risks to the network, and remediation is necessary to ensure the security and integrity of the system.
