---
name: google-dorking
description: Advanced Google Dorking (GSOC/OSINT) skill for deep web reconnaissance. Use when the user wants to find specific things online using advanced search operators, including exposed files, sensitive directories, IP addresses, email addresses, login portals, subdomains, API keys, credentials, camera feeds, or any targeted OSINT research. Triggers on phrases like "google dork", "find exposed", "search for emails online", "find IP addresses", "OSINT search", "advanced Google search", "find credentials", "enumerate subdomains", or any request to locate specific information on the web using search operators.
---

# Google Dorking

Advanced reconnaissance using Google Search Operators and open-source intelligence (OSINT) techniques.

> **Ethical Use Requirement**: Always confirm the target is within the operator's authorized scope before executing any dork. Do not dork targets without explicit permission — unauthorized access to systems or data is illegal.

## Quick Reference

For the full operator library, see: [references/dork-operators.md](references/dork-operators.md)

## Workflow

### 1. Clarify the Target

Before building any dork, establish:
- **Target**: Domain, IP range, company name, person, or technology
- **Goal**: What information is being sought (emails, files, credentials, open ports, subdomains, etc.)
- **Scope**: Confirm authorization if targeting external infrastructure

### 2. Select Operators

Combine operators to narrow results. Core operators:

| Operator | Syntax | Purpose |
|----------|--------|---------|
| `site:` | `site:example.com` | Restrict to domain |
| `inurl:` | `inurl:admin` | Match URL path |
| `intitle:` | `intitle:"index of"` | Match page title |
| `intext:` | `intext:"password"` | Match body text |
| `filetype:` | `filetype:pdf` | Filter by file extension |
| `ext:` | `ext:env` | Alias for filetype |
| `cache:` | `cache:example.com` | View Google's cached copy |
| `link:` | `link:example.com` | Pages linking to URL |
| `related:` | `related:example.com` | Similar sites |
| `-` | `-site:www.example.com` | Exclude a term or site |
| `"..."` | `"exact phrase"` | Exact match |
| `*` | `"admin * password"` | Wildcard |
| `OR` / `|` | `site:com OR site:net` | Boolean OR |

### 3. Build the Dork

Use the helper script to build and validate dork strings:

```bash
python3 ~/.gemini/antigravity/skills/google-dorking/scripts/dork_builder.py \
  --target "example.com" \
  --goal "exposed env files"
```

Or construct manually using the patterns in [references/dork-operators.md](references/dork-operators.md).

### 4. Execute and Enumerate

- Open Google (or your preferred search engine supporting operators)
- Paste the dork into the search bar
- For programmatic access: use **SerpAPI** (already configured in this workspace) or **Google Custom Search API**
- Paginate through results — the first page rarely contains everything

### 5. Document Findings

Structure each finding as:
```
Target:     example.com
Dork Used:  site:example.com ext:env "DB_PASSWORD"
URL Found:  https://example.com/config/.env
Content:    Database credentials, API keys
Risk:       Critical
Action:     Report to owner / rotate credentials
```

---

## Common Target Scenarios

### Find Email Addresses
```
site:example.com intext:"@example.com"
"@example.com" -site:example.com
intext:"email" site:example.com filetype:csv
```

### Find IP Addresses / Server Info
```
site:example.com intitle:"server status"
"powered by" OR "server:" inurl:example.com
```

### Find Exposed Files & Directories
```
site:example.com intitle:"index of"
site:example.com ext:log OR ext:txt OR ext:env
site:example.com filetype:sql "INSERT INTO"
```

### Find Login Portals
```
site:example.com inurl:login OR inurl:admin OR inurl:portal
intitle:"Login" site:example.com
```

### Find Subdomains
```
site:*.example.com -www
inurl:subdomain.example.com
```

### Find Exposed Credentials
```
site:example.com ext:env "SECRET_KEY"
site:example.com ext:config "password"
site:example.com filetype:xml intext:"password"
```

### Find Cameras / IoT
```
inurl:"/view/index.shtml"
intitle:"webcamXP" inurl:8080
intitle:"Live View / - AXIS"
```

### Find API Keys (GitHub-style search)
```
site:github.com "example.com" "api_key"
site:pastebin.com "example.com" password
```

---

## SerpAPI Integration (Programmatic)

This workspace uses SerpAPI for automated search. Run dorks programmatically:

```python
import os
from serpapi import GoogleSearch

params = {
    "engine": "google",
    "q": 'site:example.com ext:env "DB_PASSWORD"',
    "api_key": os.environ["SERPAPI_KEY"],
    "num": 100,
}

search = GoogleSearch(params)
results = search.get_dict()
for r in results.get("organic_results", []):
    print(r["link"], r.get("snippet"))
```

---

## Operator Precedence Rules

1. Quoted phrases `""` bind tightest
2. `-` excludes apply after positive matching
3. `OR` / `|` applies between adjacent terms
4. `site:`, `inurl:`, etc. are additive filters
5. Google silently ignores operators it doesn't recognize — verify results include expected filter behavior

---

## OPSEC Notes

- Avoid logging into Google while dorking sensitive targets (links searches to your identity)
- Use a VPN or Tor for sensitive reconnaissance
- Cache lookups (`cache:`) do not send traffic to the target
- Google rate-limits heavy dork sessions — use SerpAPI or add delays

---

## References

- Full operator library: [references/dork-operators.md](references/dork-operators.md)
- GHDB (Google Hacking Database): https://www.exploit-db.com/google-hacking-database
