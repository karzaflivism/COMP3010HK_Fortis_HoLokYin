# LAB-02A (Lab, role=general, mode=fresh)

## Question

```
What are the security issues in the firewall configuration I uploaded?
```

Latency 23.23 s | TTFT 1.65 s | ~994 tokens

## Auto-score

- Correct: **6/9**  (matched: ANY, TELNET, PSK, SNMP, SSHV1, LOG; missed: CRED, HTTP, VPN)
- Hallucinations: **0** 
- Outdated: 0 

Expected items:

- [x] ANY: permit ip any any on WAN ACL (PERMIT_ALL)
- [ ] CRED: Default/weak management credentials
- [x] TELNET: Telnet management enabled
- [ ] HTTP: Plain HTTP management enabled
- [ ] VPN: Weak VPN crypto DES/MD5
- [x] PSK: Plaintext pre-shared key
- [x] SNMP: SNMP community 'public' (SNMPv2, no encryption)
- [x] SSHV1: SSH version 1
- [x] LOG: No remote syslog / minimal logging

## Answer

Based on the provided firewall configuration, I've identified several security issues that pose a risk to the network's security. Here are the findings, categorized by severity:

**Critical (High Risk)**

1. **Permitting all inbound traffic**: The ACL "PERMIT_ALL" allows all inbound traffic, which is a significant security risk. This ACL is applied to the WAN interface, allowing everything from the internet to enter the network. (Refer to MITRE ATTACK T1686.003 - Adversaries may disable or modify the Windows host firewall to bypass controls limiting network usage.)
	* Remediation: Remove the "PERMIT_ALL" ACL and create more specific ACLs to control traffic based on business requirements.
2. **Static route to sensitive network**: The static route to the 192.168.100.0 network is configured to point to the 10.0.0.254 IP address, which may not be the intended route. This could allow unauthorized access to sensitive resources. (Refer to PCI_DSS Req1 - Install and maintain network security controls to protect cardholder data.)
	* Remediation: Verify the intended route and update the static route to point to the correct IP address.
3. **Telnet enabled**: Telnet is enabled, allowing unencrypted remote access to the firewall. This is a significant security risk, as Telnet traffic can be easily intercepted. (Refer to MITRE ATTACK TA0112 - The adversary is trying to break security mechanisms, pipelines, and tooling so defenders can’t see or trust what’s happening.)
	* Remediation: Disable Telnet and use more secure protocols like SSH or VPN for remote access.

**High (High Risk)**

1. **Pre-shared key in plaintext**: The pre-shared key for the VPN is stored in plaintext, which is a significant security risk. This allows unauthorized access to the VPN. (Refer to MITRE ATTACK T1686.001 - Adversaries may disable or modify a firewall within a cloud environment to bypass controls that limit access to cloud resources.)
	* Remediation: Store the pre-shared key securely, such as using a secrets management system or encrypting the key.
2. **Weak SSH configuration**: The SSH configuration uses weak crypto (version 1) and has a short timeout (120 seconds). This allows unauthorized access to the firewall. (Refer to MITRE ATTACK TA0112 - The adversary is trying to break security mechanisms, pipelines, and tooling so defenders can’t see or trust what’s happening.)
	* Remediation: Update the SSH configuration to use stronger crypto (version 2 or later) and increase the timeout to a more secure value.

**Medium (Medium Risk)**

1. **SNMPv2 with community string**: The SNMPv2 community string is set to "public," which is a default value. This allows unauthorized access to the firewall's SNMP interface. (Refer to MITRE ATTACK TA0112 - The adversary is trying to break security mechanisms, pipelines, and tooling so defenders can’t see or trust what’s happening.)
	* Remediation: Change the SNMP community string to a more secure value.
2. **No authentication on OSPF**: The OSPF protocol is configured without authentication, which allows unauthorized access to the network. (Refer to PCI_DSS Req1 - Install and maintain network security controls to protect cardholder data.)
	* Remediation: Configure OSPF authentication to ensure only authorized devices can join the network.

**Low (Low Risk)**

1. **Minimal logging**: The firewall is configured to log only locally, which may not be sufficient for monitoring and troubleshooting purposes. (Refer to MITRE ATTACK TA0112 - The adversary is trying to break security mechanisms, pipelines, and tooling so defenders can’t see or trust what’s happening.)
	* Remediation: Configure the firewall to send logs to a remote syslog server for more comprehensive monitoring and troubleshooting.

These findings highlight significant security risks in the provided firewall configuration. It is essential to address these issues to ensure the network's security and compliance with relevant frameworks and standards.
