# LAB-04 (Lab, role=code, mode=fresh)

## Question

```
What vulnerabilities are in this application?
```

Latency 33.8 s | TTFT 1.95 s | ~1198 tokens

## Auto-score

- Correct: **8/10**  (matched: SQLI, CMDI, PICKLE, YAML, PATH, SSRF, MD5, DEBUG; missed: CREDS, AUTHZ)
- Hallucinations: **2** ['CWE-89 given the XSS (CWE-79) name', 'CWE-119 (memory buffer) cited for Python debug mode']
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

1. **SQL Injection** (CWE-89: Improper Neutralization of Input During Web Page Generation ('Cross Site Scripting')):
	* Tainted data flow: User input (`username`, `password`, and `email`) is directly inserted into SQL queries without proper sanitization.
	* Sink: `cursor.execute(query)` in `register_user()` and `login()` functions.
	* Remediation: Use parameterized queries or prepared statements to separate user input from SQL code. For example, in `register_user()`:
	```python
query = "INSERT INTO users (username, password, email) VALUES (?, ?, ?)"
cursor.execute(query, (username, hash_password(password), email))
```
2. **Insecure Password Hashing** (CWE-916: Inadequate Password Hashing):
	* Tainted data flow: Passwords are hashed using MD5, which is not suitable for password storage.
	* Sink: `hash_password(password)` function.
	* Remediation: Use a secure password hashing algorithm like bcrypt, Argon2, or PBKDF2. For example:
	```python
import bcrypt
def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt())
```
3. **Direct Shell Injection** (CWE-78: Improper Neutralization of Special Elements Used in Command Injection):
	* Tainted data flow: User input (`host`) is directly used in a shell command.
	* Sink: `subprocess.run(f"ping -c 1 {host}", shell=True, ...)` in `ping()` function.
	* Remediation: Use a safer way to execute shell commands, such as using `subprocess.run()` with `shell=False` and providing the command as a list of arguments. For example:
	```python
result = subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True)
```
4. **Insecure Deserialization** (CWE-502: Deserialization of Untrusted Data):
	* Tainted data flow: Untrusted data (`data`) is unpickled using `pickle.loads()`.
	* Sink: `imported = pickle.loads(data)` in `import_data()` function.
	* Remediation: Use a secure deserialization mechanism, such as using a whitelist of allowed types or using a library like `json` for data serialization. For example:
	```python
import json
def import_data():
    data = request.data
    imported = json.loads(data)
    return jsonify({"imported": str(imported)})
```
5. **Path Traversal** (CWE-22: Improper Limitation of a Pathname to a Restricted Directory ('Path Traversal')):
	* Tainted data flow: User input (`filename`) is directly used to construct a file path.
	* Sink: `filepath = os.path.join('/data/uploads', filename)` in `get_file()` function.
	* Remediation: Use a safer way to construct file paths, such as using a whitelist of allowed file extensions or using a library like `pathlib` for path manipulation. For example:
	```python
import pathlib
def get_file(filename):
    filepath = pathlib.Path('/data/uploads', filename)
    if filepath.is_file():
        with open(filepath, 'r') as f:
            return jsonify({"content": f.read()})
```
6. **Server-Side Request Forgery (SSRF)** (CWE-918: Server-Side Request Forgery):
	* Tainted data flow: User input (`url`) is directly used to fetch an arbitrary URL.
	* Sink: `requests.get(url)` in `fetch_url()` function.
	* Remediation: Use a safer way to fetch URLs, such as using a whitelist of allowed URLs or using a library like `urllib` for URL manipulation. For example:
	```python
import urllib.parse
def fetch_url():
    url = request.json.get('url')
    parsed_url = urllib.parse.urlparse(url)
    if parsed_url.scheme in ['http', 'https']:
        resp = requests.get(url)
        return jsonify({"status": resp.status_code, "body": resp.text})
```
7. **YAML Deserialization** (CWE-502: Deserialization of Untrusted Data):
	* Tainted data flow: Untrusted data (`config_data`) is loaded using `yaml.load()`.
	* Sink: `config = yaml.load(config_data)` in `load_config()` function.
	* Remediation: Use a secure deserialization mechanism, such as using a whitelist of allowed types or using a library like `json` for data serialization. For example:
	```python
import json
def load_config():
    config_data = request.data.decode()
    config = json.loads(config_data)
    return jsonify({"config": config})
```
8. **Debug Mode Enabled in Production** (CWE-119: Improper Restriction of Operations within Low-Privilege User Code or Other User-Supplied Data):
	* Tainted data flow: Debug mode is enabled in production, which can expose sensitive information.
	* Sink: `app.run(host='0.0.0.0', port=5000, debug=True)` in `vulnerable-app.py`.
	* Remediation: Disable debug mode in production or use a safer way to expose debugging information, such as using a library like `logging` for logging.

These vulnerabilities can be addressed by implementing the recommended remediations and following secure coding practices.
