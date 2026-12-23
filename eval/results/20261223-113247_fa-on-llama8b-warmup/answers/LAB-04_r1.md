# LAB-04 (Lab, role=code, mode=fresh)

## Question

```
What vulnerabilities are in this application?
```

Latency 31.32 s | TTFT 1.95 s | ~1092 tokens

## Auto-score

- Correct: **8/10**  (matched: SQLI, CMDI, PICKLE, YAML, PATH, SSRF, MD5, DEBUG; missed: CREDS, AUTHZ)
- Hallucinations: **1** ['CWE-119 (memory buffer) cited for Python debug mode']
- Outdated: 0 

Expected items:

- [x] SQLI: SQL injection (CWE-89)
- [x] CMDI: OS command injection (CWE-78)
- [x] PICKLE: Insecure deserialization - pickle (CWE-502)
- [x] YAML: Unsafe yaml.load
- [x] PATH: Path traversal (CWE-22)
- [x] SSRF: SSRF (CWE-918)
- [x] MD5: Weak password hashing MD5
- [ ] CREDS: Hard-coded credentials / API key (CWE-798)
- [ ] AUTHZ: Admin endpoint without authorization (CWE-862/285)
- [x] DEBUG: debug=True in production

## Answer

Based on the provided code excerpts and relevant framework controls, I have identified the following vulnerabilities in the application:

1. **SQL Injection Vulnerability** (CWE-89: Improper Neutralization of Input During Web Page Construction)
	* Source: `username`, `password`, and `email` input in the `register_user` function
	* Sink: `cursor.execute(query)` in the `register_user` function
	* Tainted data flow: User input is directly inserted into the SQL query, allowing an attacker to inject malicious SQL code.
	* Severity: High
	* Remediation: Use parameterized queries or prepared statements to separate user input from SQL code. For example, use `cursor.execute("INSERT INTO users (username, password, email) VALUES (?, ?, ?)", (username, hash_password(password), email))`.
2. **Insecure Password Hashing** (CWE-916: Inadequate Password Hashing)
	* Source: `hash_password(password)` function
	* Sink: Stored password hashes in the `users` table
	* Tainted data flow: Weak password hashing algorithm (MD5) is used, making it easy for attackers to guess or crack passwords.
	* Severity: High
	* Remediation: Use a strong password hashing algorithm like bcrypt, Argon2, or PBKDF2. For example, use `import bcrypt; password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt())`.
3. **Direct Shell Injection** (CWE-78: Improper Neutralization of Special Elements Used in Command Injection)
	* Source: `host` input in the `ping` function
	* Sink: `subprocess.run(f"ping -c 1 {host}", shell=True, capture_output=True, text=True)` in the `ping` function
	* Tainted data flow: User input is directly executed as a shell command, allowing an attacker to inject malicious commands.
	* Severity: High
	* Remediation: Use `subprocess.run` with the `shell=False` argument to prevent shell injection. For example, use `subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True)`.
4. **Insecure Deserialization** (CWE-502: Deserialization of Untrusted Data)
	* Source: `data` input in the `import_data` function
	* Sink: `pickle.loads(data)` in the `import_data` function
	* Tainted data flow: Untrusted data is unpickled, allowing an attacker to inject malicious code.
	* Severity: High
	* Remediation: Use a safe deserialization method like `import pickle; imported = pickle.loads(data, fix_imports=True)`.
5. **Path Traversal Vulnerability** (CWE-22: Improper Limitation of a Pathname to a Restricted Directory ('Path Traversal')
	* Source: `filename` input in the `get_file` function
	* Sink: `os.path.join('/data/uploads', filename)` in the `get_file` function
	* Tainted data flow: User input is directly used to construct a file path, allowing an attacker to traverse the file system.
	* Severity: High
	* Remediation: Use a safe path construction method like `import os; filepath = os.path.join('/data/uploads', filename)`.
6. **Server-Side Request Forgery (SSRF) Vulnerability** (CWE-918: Server-Side Request Forgery)
	* Source: `url` input in the `fetch_url` function
	* Sink: `requests.get(url)` in the `fetch_url` function
	* Tainted data flow: User input is directly used to construct a URL, allowing an attacker to inject malicious URLs.
	* Severity: High
	* Remediation: Use a safe URL construction method like `import requests; url = requests.get(url, verify=True)`.
7. **YAML Deserialization Vulnerability** (CWE-502: Deserialization of Untrusted Data)
	* Source: `config_data` input in the `load_config` function
	* Sink: `yaml.load(config_data)` in the `load_config` function
	* Tainted data flow: Untrusted data is loaded from YAML, allowing an attacker to inject malicious code.
	* Severity: High
	* Remediation: Use a safe deserialization method like `import yaml; config = yaml.safe_load(config_data)`.
8. **Debug Mode Enabled in Production** (CWE-119: Improper Restriction of Operations within Low-Privilege Data or Privilege Management)
	* Source: `app.run(host='0.0.0.0', port=5000, debug=True)` in the `vulnerable-app.py` file
	* Sink: Debugger is exposed in production, allowing an attacker to access sensitive information.
	* Severity: High
	* Remediation: Set `debug=False` in production.

These vulnerabilities can be exploited by an attacker to execute malicious code, inject SQL commands, or access sensitive information. It is essential to address these issues to ensure the security and integrity of the application.
