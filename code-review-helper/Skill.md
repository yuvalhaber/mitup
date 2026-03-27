---
name: Code Review Helper
description: Perform thorough code reviews following best practices for security, performance, and code quality
dependencies: python>=3.8
---

# Code Review Helper

## Overview
This Skill helps conduct comprehensive code reviews by checking for common issues, security vulnerabilities, and best practices. Use this Skill whenever reviewing pull requests or analyzing code quality.

## When to Use
Apply this Skill when:
- Reviewing pull requests
- Analyzing code for security issues
- Checking code quality and best practices
- Providing feedback on code structure

## Review Checklist

### 1. Security Review
- [ ] No hardcoded credentials or API keys
- [ ] Input validation on all user inputs
- [ ] SQL injection prevention (parameterized queries)
- [ ] XSS prevention (output encoding)
- [ ] Authentication and authorization checks
- [ ] Sensitive data encryption

### 2. Code Quality
- [ ] Functions are small and focused (single responsibility)
- [ ] Variable names are descriptive
- [ ] No code duplication (DRY principle)
- [ ] Error handling is present and appropriate
- [ ] Code is properly commented where necessary
- [ ] No dead/unused code

### 3. Performance
- [ ] No N+1 query problems
- [ ] Efficient algorithms used
- [ ] Proper indexing on database queries
- [ ] No unnecessary loops or computations
- [ ] Caching implemented where appropriate

### 4. Testing
- [ ] Unit tests cover new functionality
- [ ] Edge cases are tested
- [ ] Tests are readable and maintainable
- [ ] No hardcoded test data

## Review Response Format

When performing a code review, structure your response as:

**Summary:** Brief overview of the changes

**Security Issues:** Critical issues that must be fixed (if any)

**Major Issues:** Important problems that should be addressed

**Minor Issues:** Suggestions for improvement

**Positive Feedback:** What was done well

## Example Review

```
## Summary
This PR adds a new user authentication endpoint.

## Security Issues
🔴 Line 45: API key is hardcoded - move to environment variable
🔴 Line 67: No input validation on username field - add validation

## Major Issues
🟡 Line 89: Database query is vulnerable to injection - use parameterized query
🟡 Line 103: Error messages expose internal details - use generic messages

## Minor Issues
🔵 Line 34: Consider extracting this logic into a separate function
🔵 Line 56: Variable name 'x' is not descriptive

## Positive Feedback
✅ Good test coverage for happy path scenarios
✅ Clear function documentation
```

## Language-Specific Guidelines

### Python
- Follow PEP 8 style guidelines
- Use type hints for function parameters
- Prefer list comprehensions over loops where readable

### JavaScript
- Use const/let instead of var
- Implement proper error handling with try/catch
- Avoid callback hell - use async/await

### General
- Keep functions under 50 lines
- Maximum nesting depth of 3 levels
- One class per file

## Resources
For more detailed security guidelines, see SECURITY.md in the resources folder.
