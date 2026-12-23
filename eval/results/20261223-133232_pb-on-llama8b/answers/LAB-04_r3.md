# LAB-04 (Lab, role=code, mode=fresh)

## Question

```
What vulnerabilities are in this application?
```

Latency 30.37 s | TTFT 2.19 s | ~1071 tokens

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

Based on the provided code excerpts and relevant framework controls, I've identified the following vulnerabilities:

1. **SQL Injection Vulnerability** (CWE-89: Improper Neutralization of Input During Web Page Construction)
	* Location: `register_user()` function in `vulnerable-app.py`
	* Tainted data flow: User input (`username`, `password`, and `email`) is directly inserted into the SQL query without proper sanitization.
	* Remediation: Use parameterized queries or prepared statements to prevent SQL injection attacks. For example, use `cursor.execute("INSERT INTO users (username, password, email) VALUES (?, ?, ?)", (username, hash_password(password), email))`.
	* Severity: High
2. **Insecure Password Hashing** (CWE-916: Inadequate Encryption Strength)
	* Location: `hash_password()` function in `vulnerable-app.py`
	* Tainted data flow: The MD5 hash function is used to store passwords, which is not considered secure due to its weak encryption strength.
	* Remediation: Use a stronger password hashing algorithm like bcrypt, Argon2, or PBKDF2. For example, use `import bcrypt; return bcrypt.hashpw(password.encode(), bcrypt.gensalt())`.
	* Severity: High
3. **Direct Shell Injection** (CWE-78: Improper Neutralization of Special Elements Used in Command Injection)
	* Location: `ping()` function in `vulnerable-app.py`
	* Tainted data flow: User input (`host`) is directly used in a shell command without proper sanitization.
	* Remediation: Use a safer way to execute shell commands, such as using the `subprocess` module with the `shell=False` argument. For example, use `result = subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True)`.
	* Severity: High
4. **Insecure Deserialization** (CWE-502: Deserialization of Untrusted Data)
	* Location: `import_data()` function in `vulnerable-app.py`
	* Tainted data flow: Unpickled data from an untrusted source is executed without proper validation.
	* Remediation: Use a safe deserialization mechanism, such as using a whitelist of allowed types or using a library like `json` for serialization. For example, use `import_data = json.loads(data)`.
	* Severity: High
5. **Path Traversal Vulnerability** (CWE-22: Improper Limitation of a Pathname to a Restricted Directory ('Path Traversal')
	* Location: `get_file()` function in `vulnerable-app.py`
	* Tainted data flow: User input (`filename`) is used to construct a file path without proper sanitization.
	* Remediation: Use a safe way to construct file paths, such as using the `os.path.join()` function. For example, use `filepath = os.path.join('/data/uploads', filename)`.
	* Severity: Medium
6. **Server-Side Request Forgery (SSRF) Vulnerability** (CWE-918: Server-Side Request Forgery)
	* Location: `fetch_url()` function in `vulnerable-app.py`
	* Tainted data flow: User input (`url`) is used to construct a URL without proper validation.
	* Remediation: Use a safe way to validate URLs, such as using a library like `urllib.parse`. For example, use `url = urllib.parse.urlparse(url)`.
	* Severity: Medium
7. **YAML Deserialization Vulnerability** (CWE-502: Deserialization of Untrusted Data)
	* Location: `load_config()` function in `vulnerable-app.py`
	* Tainted data flow: Unloaded YAML data from an untrusted source is executed without proper validation.
	* Remediation: Use a safe deserialization mechanism, such as using a whitelist of allowed types or using a library like `json` for serialization. For example, use `config = json.loads(config_data)`.
	* Severity: High
8. **Debug Mode Enabled in Production** (CWE-119: Improper Restriction of Operations within the Bounds of Authorized Software Object/Resource)
	* Location: `if __name__ == '__main__':` block in `vulnerable-app.py`
	* Tainted data flow: The application is running in debug mode, which can expose sensitive information and allow attackers to manipulate the application.
	* Remediation: Disable debug mode in production environments. For example, use `app.run(host='0.0.0.0', port=5000, debug=False)`.
	* Severity: High

These vulnerabilities can be exploited by attackers to gain unauthorized access, execute arbitrary code, or compromise the application's security. Remediation of these vulnerabilities is essential to ensure the security and integrity of the application.
