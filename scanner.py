import requests
import sys
import json
from urllib.parse import urlparse

def analyze_headers(headers):
    checks = {
        "HSTS": "Strict-Transport-Security" in headers,
        "X-Frame-Options": "X-Frame-Options" in headers,
        "X-Content-Type-Options": "X-Content-Type-Options" in headers,
        "CSP": "Content-Security-Policy" in headers
    }
    return checks

def analyze_cookies(cookie_jar):
    results = []
    for cookie in cookie_jar:
        results.append({
            "name": cookie.name,
            "HttpOnly": cookie.has_nonstandard_attr('HttpOnly') or cookie.rest.get('HttpOnly') is not None,
            "Secure": cookie.secure
        })
    return results

def scan(url):
    if not url.startswith('http'):
        url = 'https://' + url
    
    print(f"[*] Starting Automation Scan on: {url}")
    try:
        response = requests.get(url, timeout=10, allow_redirects=True)
        
        report = {
            "target": url,
            "status_code": response.status_code,
            "headers": analyze_headers(response.headers),
            "cookies": analyze_cookies(response.cookies),
            "server": response.headers.get('Server', 'Unknown'),
            "powered_by": response.headers.get('X-Powered-By', 'Unknown'),
            "vulnerabilities": []
        }

        # Header Vulnerabilities
        if not report['headers']['HSTS']:
            report['vulnerabilities'].append("Missing HSTS Header (Risk: MitM)")
        if not report['headers']['X-Frame-Options']:
            report['vulnerabilities'].append("Missing X-Frame-Options (Risk: Clickjacking)")
        
        # Cookie Vulnerabilities
        for cookie in report['cookies']:
            if not cookie['HttpOnly']:
                report['vulnerabilities'].append(f"Cookie '{cookie['name']}' missing HttpOnly flag")
            if not cookie['Secure'] and url.startswith('https'):
                report['vulnerabilities'].append(f"Cookie '{cookie['name']}' missing Secure flag")

        return report

    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scanner.py <url>")
    else:
        target = sys.argv[1]
        result = scan(target)
        print("\n=== SCAN REPORT ===")
        print(json.dumps(result, indent=4))
