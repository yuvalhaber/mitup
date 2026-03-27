#!/usr/bin/env python3
"""
Security Scanner - Detects common security issues in code
"""

import re
from pathlib import Path
from typing import List, Dict

class SecurityIssue:
    def __init__(self, severity: str, line: int, issue: str, suggestion: str):
        self.severity = severity  # 'critical', 'high', 'medium', 'low'
        self.line = line
        self.issue = issue
        self.suggestion = suggestion

class SecurityScanner:
    def __init__(self):
        # Patterns for common security issues
        self.patterns = {
            'sql_injection': {
                'pattern': r'execute\s*\(\s*["\'].*?%s.*?["\'].*?%',
                'severity': 'critical',
                'message': 'Possible SQL injection vulnerability',
                'suggestion': 'Use parameterized queries instead'
            },
            'hardcoded_password': {
                'pattern': r'(password|passwd|pwd|secret|api_key)\s*=\s*["\'][^"\']+["\']',
                'severity': 'critical',
                'message': 'Hardcoded credentials detected',
                'suggestion': 'Move credentials to environment variables or secure vault'
            },
            'eval_usage': {
                'pattern': r'\beval\s*\(',
                'severity': 'high',
                'message': 'Usage of eval() function',
                'suggestion': 'Avoid eval() - use safer alternatives'
            },
            'shell_injection': {
                'pattern': r'(os\.system|subprocess\.call|shell=True)',
                'severity': 'high',
                'message': 'Possible command injection vulnerability',
                'suggestion': 'Use subprocess with shell=False and list of arguments'
            }
        }

    def scan_file(self, file_path: str) -> List[SecurityIssue]:
        """Scan a file for security issues"""
        issues = []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            for line_num, line in enumerate(lines, 1):
                for check_name, check_data in self.patterns.items():
                    if re.search(check_data['pattern'], line, re.IGNORECASE):
                        issues.append(SecurityIssue(
                            severity=check_data['severity'],
                            line=line_num,
                            issue=check_data['message'],
                            suggestion=check_data['suggestion']
                        ))
        except Exception as e:
            print(f"Error scanning {file_path}: {e}")

        return issues

    def scan_directory(self, directory: str, extensions: List[str] = None) -> Dict[str, List[SecurityIssue]]:
        """Scan all files in a directory"""
        if extensions is None:
            extensions = ['.py', '.js', '.java', '.php', '.rb']

        results = {}
        path = Path(directory)

        for file_path in path.rglob('*'):
            if file_path.is_file() and file_path.suffix in extensions:
                issues = self.scan_file(str(file_path))
                if issues:
                    results[str(file_path)] = issues

        return results

    def print_report(self, results: Dict[str, List[SecurityIssue]]):
        """Print a formatted security report"""
        if not results:
            print("✅ No security issues found!")
            return

        print("\n🔒 Security Scan Report\n")
        print("=" * 80)

        total_issues = sum(len(issues) for issues in results.values())
        print(f"\nFound {total_issues} potential security issues in {len(results)} files\n")

        for file_path, issues in results.items():
            print(f"\n📄 {file_path}")
            print("-" * 80)

            for issue in issues:
                severity_emoji = {
                    'critical': '🔴',
                    'high': '🟠',
                    'medium': '🟡',
                    'low': '🔵'
                }

                print(f"\n{severity_emoji.get(issue.severity, '⚪')} Line {issue.line} [{issue.severity.upper()}]")
                print(f"   Issue: {issue.issue}")
                print(f"   Suggestion: {issue.suggestion}")

def main():
    """Main function for command-line usage"""
    import sys

    if len(sys.argv) < 2:
        print("Usage: python security_scanner.py <file_or_directory>")
        sys.exit(1)

    target = sys.argv[1]
    scanner = SecurityScanner()

    if Path(target).is_file():
        issues = scanner.scan_file(target)
        results = {target: issues} if issues else {}
    else:
        results = scanner.scan_directory(target)

    scanner.print_report(results)

if __name__ == "__main__":
    main()
