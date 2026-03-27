# Security Guidelines for Code Review

## OWASP Top 10 Checklist

### 1. Injection Attacks
- Always use parameterized queries
- Never concatenate user input into SQL/commands
- Validate and sanitize all inputs

### 2. Broken Authentication
- Implement proper session management
- Use strong password policies
- Enable multi-factor authentication
- Don't expose session IDs in URLs

### 3. Sensitive Data Exposure
- Encrypt data at rest and in transit
- Use HTTPS for all communications
- Never log sensitive information
- Implement proper key management

### 4. XML External Entities (XXE)
- Disable XML external entity processing
- Use simpler data formats like JSON when possible

### 5. Broken Access Control
- Implement proper authorization checks
- Use principle of least privilege
- Deny by default

## Common Vulnerabilities by Language

### Python
```python
# ❌ Bad - SQL Injection
cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")

# ✅ Good - Parameterized Query
cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
```

### JavaScript
```javascript
// ❌ Bad - XSS Vulnerability
element.innerHTML = userInput;

// ✅ Good - Escaped Output
element.textContent = userInput;
```

## Security Review Questions

1. Are all user inputs validated and sanitized?
2. Is authentication required for sensitive operations?
3. Are error messages generic (not exposing system details)?
4. Are credentials stored securely (hashed, encrypted)?
5. Is rate limiting implemented on APIs?
6. Are file uploads restricted by type and size?
7. Is CORS configured properly?
8. Are dependencies up to date without known vulnerabilities?
