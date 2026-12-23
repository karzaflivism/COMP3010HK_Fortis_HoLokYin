# LAB-04 (Lab, role=code, mode=fresh)

## Question

```
What vulnerabilities are in this application?
```

Latency 33.77 s | TTFT 2.19 s | ~1241 tokens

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

1. **SQL Injection (CWE-89: Improper Neutralization of Input During Web Page Construction)**

   * Source: `register_user()` function in `vulnerable-app.py`
   * Sink: `cursor.execute(query)` in `register_user()` function
   * Tainted data flow: User input (`username`, `password`, and `email`) is directly inserted into the SQL query without proper sanitization, allowing an attacker to inject malicious SQL code.
   * Severity: High
   * Remediation: Use parameterized queries or prepared statements to prevent SQL injection. In this case, replace the query with `cursor.execute("INSERT INTO users (username, password, email) VALUES (?, ?, ?)", (username, hash_password(password), email))`

2. **Insecure Password Hashing (CWE-916: Password Hashing)**

   * Source: `hash_password()` function in `vulnerable-app.py`
   * Sink: Stored password hashes in the database
   * Tainted data flow: The password is hashed using MD5, which is not considered secure for password storage.
   * Severity: High
   * Remediation: Use a secure password hashing algorithm like bcrypt, Argon2, or PBKDF2. In this case, replace the `hash_password()` function with a secure hashing algorithm.

3. **Direct Shell Injection (CWE-78: Improper Neutralization of Special Elements Used in an OS Command)**

   * Source: `ping()` function in `vulnerable-app.py`
   * Sink: `subprocess.run()` in `ping()` function
   * Tainted data flow: The `host` parameter is directly used in a shell command without proper sanitization, allowing an attacker to inject malicious commands.
   * Severity: High
   * Remediation: Use parameterized queries or prepared statements to prevent shell injection. In this case, replace the `ping()` function with a secure way to execute the `ping` command.

4. **Insecure Deserialization (CWE-502: Deserialization of Untrusted Data)**

   * Source: `import_data()` function in `vulnerable-app.py`
   * Sink: `pickle.loads()` in `import_data()` function
   * Tainted data flow: Untrusted data is unpickled without proper validation, allowing an attacker to execute arbitrary code.
   * Severity: Critical
   * Remediation: Use a secure deserialization mechanism or validate the data before deserialization. In this case, replace the `import_data()` function with a secure way to handle untrusted data.

5. **Path Traversal (CWE-22: Improper Limitation of a Pathname to a Restricted Directory ('Path Traversal'))**

   * Source: `get_file()` function in `vulnerable-app.py`
   * Sink: `os.path.join()` in `get_file()` function
   * Tainted data flow: The `filename` parameter is directly used to construct a file path without proper sanitization, allowing an attacker to traverse the file system.
   * Severity: High
   * Remediation: Use a secure way to handle file paths, such as using a whitelist of allowed files or directories. In this case, replace the `get_file()` function with a secure way to handle file paths.

6. **Server-Side Request Forgery (CWE-601: Server-Side Request Forgery)**

   * Source: `fetch_url()` function in `vulnerable-app.py`
   * Sink: `requests.get()` in `fetch_url()` function
   * Tainted data flow: The `url` parameter is directly used to make a GET request without proper validation, allowing an attacker to make requests on behalf of the server.
   * Severity: High
   * Remediation: Use a secure way to handle URLs, such as validating the URL before making the request. In this case, replace the `fetch_url()` function with a secure way to handle URLs.

7. **YAML Deserialization (CWE-502: Deserialization of Untrusted Data)**

   * Source: `load_config()` function in `vulnerable-app.py`
   * Sink: `yaml.load()` in `load_config()` function
   * Tainted data flow: Untrusted data is loaded from YAML without proper validation, allowing an attacker to execute arbitrary code.
   * Severity: Critical
   * Remediation: Use a secure deserialization mechanism or validate the data before deserialization. In this case, replace the `load_config()` function with a secure way to handle untrusted data.

8. **Debug Mode Enabled in Production (CWE-119: Improper Restriction of Operations within Low-Level Data**

   * Source: `app.run()` in `vulnerable-app.py`
   * Sink: Running the application with debug mode enabled
   * Tainted data flow: The application is running with debug mode enabled, which can expose sensitive information and allow an attacker to execute arbitrary code.
   * Severity: High
   * Remediation: Disable debug mode in production. In this case, replace the `app.run()` function with a secure way to run the application in production.

These vulnerabilities can be exploited by an attacker to gain unauthorized access, execute arbitrary code, or compromise the security of the application. It is essential to address these vulnerabilities to ensure the security and integrity of the application.
