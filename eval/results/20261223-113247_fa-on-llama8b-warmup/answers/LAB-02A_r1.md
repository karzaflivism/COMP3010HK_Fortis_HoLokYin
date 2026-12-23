# LAB-02A (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the firewall configuration I uploaded?
```

Latency 17.71 s | TTFT 1.58 s | ~668 tokens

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

Based on the provided firewall configuration excerpts and relevant framework controls, I've identified several security issues:

1. **Weak Passwords** (CIS_BENCHMARKS 4.1, PCI_DSS Req1): The password for the username "admin" is "P@ssw0rd123", which is a weak password. It's recommended to use strong, unique passwords for all users and administrators. (Severity: Medium) Remediation: Change the password to a strong, unique one.

2. **Permissive ACL** (CIS_BENCHMARKS 4.1, PCI_DSS Req1): The ACL "PERMIT_ALL" allows all inbound traffic, which is a security risk. This ACL should be removed or modified to only allow necessary traffic. (Severity: High) Remediation: Remove or modify the ACL to only allow necessary traffic.

3. **Static Route to Sensitive Network** (NIST_800-53 SC-28): The static route to the network 192.168.100.0/24 is configured, which may expose sensitive information to unauthorized access. This route should be removed or modified to only allow necessary traffic. (Severity: Medium) Remediation: Remove or modify the static route to only allow necessary traffic.

4. **Telnet Enabled** (CIS_BENCHMARKS 4.1, PCI_DSS Req1): Telnet is enabled, which is a security risk. Telnet should be disabled, and SSH should be used instead. (Severity: Medium) Remediation: Disable Telnet and enable SSH.

5. **Weak SSH Configuration** (CIS_BENCHMARKS 4.1, PCI_DSS Req1): The SSH configuration uses weak crypto (version 1) and has a short timeout (120 seconds). This should be updated to use stronger crypto (version 2 or later) and a longer timeout. (Severity: Medium) Remediation: Update SSH to use stronger crypto and a longer timeout.

6. **SNMPv2 with Community String** (CIS_BENCHMARKS 4.1, PCI_DSS Req1): SNMPv2 is enabled with a community string, which is a security risk. SNMPv3 should be used instead, with secure authentication and encryption. (Severity: Medium) Remediation: Update SNMP to use SNMPv3 with secure authentication and encryption.

7. **No Authentication on OSPF** (CIS_BENCHMARKS 4.1, PCI_DSS Req1): OSPF is configured without authentication, which is a security risk. Authentication should be enabled on OSPF. (Severity: Medium) Remediation: Enable authentication on OSPF.

8. **Minimal Logging** (CIS_BENCHMARKS 4.1, PCI_DSS Req1): Minimal logging is configured, which may make it difficult to detect and respond to security incidents. Remote syslog should be configured to send logs to a central location. (Severity: Medium) Remediation: Configure remote syslog to send logs to a central location.

These security issues should be addressed to ensure the firewall configuration is secure and compliant with relevant framework controls.
